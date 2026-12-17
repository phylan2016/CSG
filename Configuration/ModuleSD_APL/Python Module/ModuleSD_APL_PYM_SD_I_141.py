{
  "Key": "DR1774830683573",
  "Name": "PYM_SD_I_141",
  "Type": "Python Module",
  "Version": 20,
  "Folder": "ModuleSD_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import re
#import traceback
import json
import inspect
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.Common_APL.PYM_Func_Common  as py_comm

from datetime import datetime
from psycopg2.extras import execute_values
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleSD_APL.APL_SQL_Functions import *
#from apl.ModuleSD_APL.APL_SetRespSD import *
from ultra.openapi.ModuleSD.OpenApiSD import ResUCCUPCInfo;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *

# ==================== SD-I-141 Mercury의 UCC와 ERP의 SO(PO) 전송 Python ====================
def processSD_I_141_Python(wflNm, instanceNm, piCode, baBody, req):
    methodNm = inspect.currentframe().f_code.co_name
    #piCode = \"SD-I-141\"
    
    # 1. 중복을 제거할 임시 딕셔너리 생성
    # (vbeln, posnr) 조합을 키로 사용
    unique_items_map = {}

    # 1. 초기화 및 시간 설정
    strBody = baBody.decode(\"UTF-8\")
    now = datetime.now()
    piDate  = now.strftime(\"%Y%m%d\")
    piTime  = now.strftime(\"%H%M%S\")

    piStat = \"S\"
    rows_del, rows_ins ,  totalRows_ins = 0, 0, 0
    errMsg = \"\"

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    ifData = createIFData(wflNm, instanceNm, piCode)

    # 3. response body JSON 파싱
    try:
        udr = setCreateResUdr(strBody, ResUCCUPCInfo());
        items = udr.d.results if (udr and udr.d and udr.d.results) else []
        
        for item in items:
            # 중복 체크의 기준이 되는 Key 조합 (테이블의 PK와 일치해야 함)
            key = (item.Exidv, item.Eannr, item.Ebeln, item.Ebelp)
            # 딕셔너리에 담으면 나중에 들어온 값으로 덮어써짐 (최신 데이터 유지)
            unique_items_map[key] = item
        
        # 2. 중복이 제거된 데이터들만 다시 리스트로 추출
        deduplicated_items = unique_items_map.values()
        totalRows_ins = len(deduplicated_items)
    except Exception as e:
        items = []
        piStat = \"E\"
        ifData.errorData = strBody
        errMsg = f\"[{methodNm}] JSON 파싱 에러: {str(e)}\"
        debug(errMsg)
        
    if not items:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] JSON Parse Error or No Data..\"
        ifData.resultCode, ifData.resultMsg = piStat, errMsg
        debug(errMsg)
    else:
        debug(f\"[{methodNm}] \" + str(instanceNm) + \" jsonDecodeUdr 후 udr => \" + str(type(udr)))
        
        conn = None
        cursor = None
        
        try:
            # 4. JDBC 파싱 및 연결 (정규식 및 그룹 이름 활용)
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
#            jdbc_string = getJdbcConnectionString(CONST_POSTGRE, CONST_MES)
            #jdbc_string = getJdbcConnectionString(CONST_POSTGRE, CONST_MESEDU)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            \"\"\"
            # 5. 응답 Data 중 첫번째 Data에서 사업장코드(werks 가져오기)
            werks = items[0].WERKS
                    
            # 6. 기존 데이터 삭제
            debug(f\"[{methodNm}] Insert 전 사업장 별 기존 데이터 삭제\")
            debug(f\"[{methodNm}] 삭제대상 사업장(werks) : \" + werks)
            cursor.execute(SQL_SDIF141_DEL, (werks,))
            rows_del = cursor.rowcount
            debug(f\"[{methodNm}] Insert 전 기존 데이터 \" + str(rows_del) + \" 삭제\")
            \"\"\"
            
            # 7. 신규 데이터 가공 및 Bulk Insert
            tem_lst = [
                (
                    item.Exidv, item.Eannr, item.Ebeln, item.Ebelp, item.J3asize, item.CrtnTyp, item.CrtnQty, item.Matnr, item.Erdat, item.Erzet, 
                    item.CrtnWgt, item.BoxWgt, item.GrsWgt, item.MatnrCs, item.ZzCustomer, item.ZzPlanning, item.ZzYear, item.Auart, item.Audat, 
                    item.DelFlag, item.FfsAddDate, item.FfsAddTime, item.FfsChngDate, item.FfsChngTime, 
                    \"S\", piDate, piTime,
                ) for item in deduplicated_items # items 대신 deduplicated_items 사용
            ]
                    
            # Update/Insert 작업
            debug(f\"[{methodNm}] Update/Insert 실행\")
            execute_values(cursor, SQL_SD_I_141_PYTHON, tem_lst, page_size=1000)
            debug(f\"[{methodNm}] inserted: \" + str(totalRows_ins) + \" rows\")
            conn.commit()
            debug(f\"[{methodNm}] Commit 완료\")
                
        except Exception as e: 
            piStat = \"E\"
            ifData.resultCode = \"E\"
            errMsg = f\"[{methodNm}] Critical Error: {str(e)}\"
            ifData.errorMsg = errMsg
            ifData.resultMsg = str(e)
            if conn: conn.rollback()
            debug(errMsg)
            #debug(traceback.format_exc())
        finally: 
            if cursor:
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn: 
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")

    if piStat == \"S\":
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows_ins)} 건 처리\"

    # 9. 최종 로그 저장 및 반환
    debug(f\"[{methodNm}] DB DELETE 건수: \" + str(rows_del) + \" INSERT 건수: \" + str(totalRows_ins))
    
    ifData.resultCode = piStat
    ifData.resData = strBody
    #rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Ins: {totalRows_ins}\")
    result = py_comm._set_response(req, ifData, piDate, piTime)
    
    return result
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}