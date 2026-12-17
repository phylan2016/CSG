{
  "Key": "DR1778666251005",
  "Name": "PYM_DMIF022",
  "Type": "Python Module",
  "Version": 12,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import inspect
from psycopg2.extras import execute_values
import re
#import traceback
import requests  # 추가 페이지 호출을 위해 필요
from datetime import datetime
import python.Common_APL.PYM_Func_Common  as py_comm
import sys
import python.Database_APL.PYM_DBConn_Custom  as py_custom


from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ResDueListSend;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_Func_Common import *

# ==================== MM-IF-022 Due List - Inbound / Outbound Delivery 전송 ====================
def processDMIF022_Python(wflNm, instanceNm, piCode, rcUDR, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name

    
    # 1. 초기화 및 시간 설정
    host = rcUDR.Request.Header.get('Host')
    authorization = rcUDR.Request.Header.get('Authorization')
    sapClient = rcUDR.Request.Header.get('sap-client')
    strBody = baBody.decode(\"UTF-8\")
    # udr parsing을 위해 replace
    strBody = strBody.replace(\"@odata.nextLink\", \"odata_nextLink\")
    
    now = datetime.now()
    piDate  = now.strftime(\"%Y%m%d\")
    piTime  = now.strftime(\"%H%M%S\")

    piStat = \"S\"
    totalRows, successRows = 0, 0
    errMsg = \"\"
    items = []

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    \"\"\"
    ifData = IfData_TI()
    reqDttm = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = \"S\", \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    debug(f\"strBody ==> {strBody}\")
    # 3. response body JSON 파싱 및 페이징 처리
    try:
        # 첫 번째 페이지 파싱
        udr = setCreateResUdr(strBody, ResDueListSend());
        debug(f\"udr 속성 리스트: {dir(udr)}\")
        debug(f\"udr ==> {udr}\")
        if udr and hasattr(udr, 'value'):
            items.extend(udr.value)
            
            # 다음 페이지가 존재할 경우 반복 호출
            while getattr(udr, 'odata_nextLink', None):
                debug(f\"다음 처리 조건 있음 : {udr.odata_nextLink}\")
                next_url = udr.odata_nextLink
                # 상대 경로로 올 경우 도메인 결합 (필요 시 주석 해제)
                if next_url.startswith('/'): next_url = \"https://\" + host + next_url
                debug(f\"[{methodNm}] Next Page 호출 중: {next_url}\")
                
                # 다음 페이지 호출 (인증 및 SSL 설정은 환경에 맞춰 조정)
                reqHeaders = {'Authorization': authorization, 'sap-client': sapClient, 'Host': host}
                response = requests.get(next_url, headers = reqHeaders, verify=False) 
                response.raise_for_status()
                
                strBody = response.text # 로그용 (마지막 페이지 내용이 남음)     
                # udr parsing을 위해 replace
                strBody = strBody.replace(\"@odata.nextLink\", \"odata_nextLink\")
                udr = setCreateResUdr(strBody, ResDueListSend())
                
                if udr and hasattr(udr, 'value'):
                    items.extend(udr.value)
                    debug(f\"[{methodNm}] 현재까지 누적 아이템: {len(items)}건\")
                else:
                    break
            totalRows = len(items)
    except Exception as e:
        debug(f\"[{methodNm}] 데이터 수집/파싱 에러: {str(e)}\")
        # 에러 발생 시 진행 중단
        piStat = \"E\"
        ifData.resultCode, ifData.resultMsg = \"E\", f\"Collect Error: {str(e)}\"
        
    # 4. DB 작업 시작
    if not items and piStat != \"E\":
        #piStat = \"E\"
        #ifData.resultCode, ifData.resultMsg = \"E\", \"No Data Found\"
        debug(f\"[{methodNm}] No Data to Process..\")
    elif piStat == \"S\":
        conn = None
        cursor = None
        
        try:
            # 5. JDBC 파싱 및 연결
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            
            # 7. 신규 데이터 가공 및 중복 제거
            # 중복된 키(item.ebeln, item.ebelp, item.zinnout, item.zscosto, item.vgbel, item.zz_seqnc, item.matn)가 있을 경우 마지막 데이터만 남김
            unique_items_dict = {}
            for item in items:
                # 중복 체크의 기준이 되는 키 설정 (예: ebeln + belp + zinnout + zscosto + vgbel + zz_seqnc + matnr)
                key = (item.ebeln, item.ebelp, item.zinnout, item.zscosto, item.vgbel, item.zz_seqnc, item.matnr) 
                unique_items_dict[key] = item
                
            unique_items = unique_items_dict.values()
            
            # 가공된 리스트 생성
            tem_lst = [
                (
                    item.ebeln, item.ebelp, item.zinnout, item.zscosto, item.vgbel, item.zz_seqnc, item.matnr, item.lifnr, item.name1, item.reswk, 
                    item.zz_farbpl, item.zz_fline, item.werks, item.zz_tarbpl, item.zz_tline, item.menge, item.meins, item.lfdat.replace(\"-\", \"\") if item.lfdat else None, item.uzeit.replace(\":\", \"\") if item.uzeit else None, item.verur, 
                    item.maktx1, item.zz_style, item.maktx2, item.groes, item.atwrt, item.atwtb, item.zz_vbeln, item.zz_posnr, item.zz_buydt.replace(\"-\", \"\") if item.zz_buydt else None, item.satnr, piCode, piStat, piDate, piTime
                ) for item in unique_items
            ]
                        
            # 8. Insert 실행
            debug(f\"[{methodNm}] 중복 제거 후 {len(tem_lst)}건 Insert 실행\")
            execute_values(cursor, SQL_DMIF022_INS, tem_lst, page_size=1000)
            conn.commit()
            debug(f\"[{methodNm}] Commit 완료\")
            successRows = len(items)
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] DB Critical Error: {str(e)}\"
            ifData.resultMsg = errMsg
            if conn: conn.rollback()
            debug(errMsg)
            #debug(traceback.format_exc())
        finally: 
            if cursor: cursor.close()
            if conn: conn.close()

    if piStat == \"S\":
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(successRows)} 건 처리\"

    # 9. 최종 로그 저장 및 반환
    debug(f\"[{methodNm}] 최종결과 - {successRows} / {totalRows} 건\")
    
    ifData.resultCode = piStat
    ifData.resData = strBody # 마지막으로 받은 응답 본문 저장
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Total: {successRows} / {totalRows} 건\")
    
    return",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a\\Configuration.zip"
}