{
  "Key": "DR1789547160695",
  "Name": "PYM_DMIF029",
  "Type": "Python Module",
  "Version": 2,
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
import requests
from urllib.parse import urljoin
import inspect
from psycopg2.extras import execute_values
import time
from datetime import datetime
import json
#import traceback
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom


from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ReqVendorlistRecv;
from ultra.Common_Ultra.UFL_Audit import IfData_TI


# ==================== DM-IF029 Vendor List 수신 Python ====================
def processDMIF029_Python(wflNm, instanceNm, piCode, rcUDR, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name

    # 1. 초기화 및 시간 설정
    piStat = \"S\"
    rows_del = 0
    rows_ins = 0; totalRows_ins = 0; successCnt_ins = 0; errorCnt_ins = 0

    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")

    debug(f\"[{methodNm}] START | instanceNm: \" + str(instanceNm))
    #debug(f\"[{methodNm}] Response Body: \" + str(strBody))
    
    # I/F Log 관련값 세팅
    ifData = createIFData(wflNm, instanceNm, piCode)

    try:
        strBody = baBody.decode(\"UTF-8\")
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] System Error: \" + str(e)
        ifData.resultMsg = \"System Error: \" + errMsg[:500]
        debug(errMsg)
        #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())

        ifData.resData = baBody
        rtn = saveIfLog(ifData)
        return

    # response body JSON 파싱
    # 모든 페이지를 수집한 후에만 DB에 반영하여 중간 실패 시 일부 데이터만 저장되지 않도록 한다.
    items = []
    try:
        # 원 요청의 인증정보와 SAP 클라이언트, 세션 쿠키를 다음 페이지 요청에도 전달한다.
        headers = rcUDR.Request.Header
        host = headers.get('Host')
        reqHeaders = {
            key: headers.get(key)
            for key in ('Authorization', 'sap-client', 'Host', 'Cookie')
            if headers.get(key)
        }        
        # 다음 페이지부터는 직전에 호출한 URL을 기준으로 상대경로를 해석한다.
        base_url = 'https://' + host + '/' if host else ''
        visited = set()
        page_count = 0

        while True:
            page = json.loads(strBody)
            if not isinstance(page, dict) or not isinstance(page.get('value'), list):
                raise ValueError('OData 응답에 목록 형식의 value 필드가 없거나 응답 구조가 올바르지 않습니다.')

            # nextLink는 원본 JSON에서 읽고, Vendor UDR에는 value 배열만 전달한다.            
            udr = setCreateResUdr(
                json.dumps({'value': page['value']}, ensure_ascii=False),
                ReqVendorlistRecv()
            )
            if udr is None or (page['value'] and not udr.value):
                raise ValueError('거래처 페이지 데이터를 UDR로 변환하지 못했습니다.')

            # 현재 페이지 데이터를 누적한 후 다음 페이지 유무를 확인한다.
            items.extend(udr.value or [])
            page_count += 1
            debug(f\"[{methodNm}] 페이지 {page_count}, 누적 건수: {len(items)}\")

            # count나 현재 페이지 건수로 종료하지 않는다. nextLink가 없으면 마지막 페이지이다.
            next_link = page.get('@odata.nextLink')
            if not next_link:
                break
            if not isinstance(next_link, str):
                raise ValueError('@odata.nextLink가 문자열 형식이 아닙니다.')
            next_url = urljoin(base_url, next_link)
            if not next_url.startswith(('https://', 'http://')):
                raise ValueError('@odata.nextLink를 HTTP URL로 변환하지 못했습니다. 원 요청의 Host와 링크 값을 확인하세요.')
            # 동일한 다음 페이지 URL이 반복되면 무한 호출을 막기 위해 오류로 종료한다.
            if next_url in visited:
                raise ValueError('동일한 @odata.nextLink가 반복되어 페이지 수집을 중단합니다.')
            visited.add(next_url)
            debug(f\"[{methodNm}] Next Page: {next_url}\")
            # SAP가 준 다음 URL을 그대로 사용한다. $top/$count/$skiptoken을 다시 붙이지 않는다.            
            response = requests.get(next_url, headers=reqHeaders, verify=False, timeout=120)
            # HTTP 4xx/5xx도 수집 실패로 처리한다.
            response.raise_for_status()
            strBody = response.text
            base_url = next_url

    except Exception as e:
        # 호출 또는 파싱이 한 번이라도 실패하면 E로 기록하고 아래 DB 저장 분기를 건너뛴다.
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.resultMsg = f\"페이지 데이터 수집 오류: {e}\"[:500]
        ifData.errorData = strBody
        debug(f\"[{methodNm}] {ifData.resultMsg}\")

    if piStat == \"S\" and not items:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.resultMsg = \"JSON Parse Error or No Data\"
        ifData.errorData = strBody
    elif piStat == \"S\":
        itemCount = len(items)
        debug(f\"[{methodNm}] 처리할 아이템 수: \" + str(itemCount))
        
        conn = None
        cursor = None
        
        try:
            # JDBC 연결 문자열 가져오기
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            
            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
                                    
            # =========== 신규 데이터 Update/Insert ===========
            # vendor 리스트 생성
            vendor_lst = []
            for item in items:
                vendor_lst.append((
            \t\titem.Vendor, item.Vendorname, ifData.piCode, piDate, piTime, \"S\"
                ))

            # Insert 작업
            debug(f\"[{methodNm}] Insert 실행, count = {len(vendor_lst)}\")
            execute_values(cursor, SQL_DMIF029_SET, vendor_lst, page_size=1000)
            conn.commit()
            debug(f\"[{methodNm}] Commit 완료\")

            piStat = \"S\"
            ifData.resultCode = piStat
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(vendor_lst))} 건 처리\"
            debug(f\"[{methodNm}] piStat = {piStat} -> I/F 로그 성공 처리\")        
                
        except psycopg2.Error as e:
            piStat = \"E\"
            errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
            ifData.resultMsg = errMsg[:500]
            debug(errMsg)
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction Rolled Back\")
                
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] Error: \" + str(e)
            ifData.resultMsg = errMsg
            debug(errMsg)
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction Rolled Back\")
                
        finally: 
            if cursor is not None: 
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn is not None: 
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")

    if piStat == \"E\":
        ifData.resultCode = piStat
        debug(f\"[{methodNm}] piStat = E -> I/F 로그 실패 처리\")
        
    ifData.resData = strBody
    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] saveIfLog 결과: \" + str(rtn) + \" | traceID: \" + str(ifData.traceID))
    
    debug(f\"[{methodNm}] END | instanceNm: \" + instanceNm + \" | 최종 상태: \" + piStat)
    return
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}