{
  "Key": "DR1765236583835",
  "Name": "PYM_DMIF005",
  "Type": "Python Module",
  "Version": 14,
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
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ResStandardSet
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *

# ==================== DM-IF005 설비 타입 수신 Python ====================
def processDMIF005_Python(wflNm, instanceNm, piCode, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name

    
    # 초기화
    strBody = baBody.decode(\"UTF-8\")
    piStat = \"S\"
    rows = 0; totalRows = 0; successCount = 0; errorCount = 0
    
    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")
    
    debug(f\"[{methodNm}] START | instanceNm: \" + str(instanceNm))
    
    # I/F Log 관련값 세팅
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    try:
        # Response Body JSON 파싱
        udr = ResStandardSet()
        udr = setCreateResUdr(strBody, udr)
        debug(f\"[{methodNm}] \" + str(instanceNm) + \" jsonDecodeUdr 후 udr => \" + str(type(udr)))

        if py_comm.detect_format(strBody) != FORMAT_JSON:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorData = strBody
            errMsg = f\"[{methodNm}] JSON 이외의 데이터 포맷\"
            ifData.errorMsg = errMsg
            debug(errMsg)
        elif not (udr and udr.d and udr.d.results):
            debug(f\"[{methodNm}] JSON 파싱 실패\")
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"JSON Parse Error or No Data\"
            ifData.errorData = strBody
        else:
            items = udr.d.results
            itemCount = len(items)
            debug(f\"[{methodNm}] 처리할 아이템 수: \" + str(itemCount))
            
            # standard 리스트 생성
            standard_item_lst = []
            for item in items:
                standard_item_lst.append((
                    item.STD_CODE, item.STD_CODE_DESC, item.STD_CODE2, item.STD_CODE_DESC1
                ))
            debug(f\"[{methodNm}] Standard list built: \" + str(len(standard_item_lst)))
            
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
                
                # DB Insert_Update
                if standard_item_lst:
                    totalRows = len(standard_item_lst)
                    debug(f\"[{methodNm}] Starting Standard Insert...\")
                    
                    try:
                        cursor.executemany(SQL_DMIF005, standard_item_lst)
                        successCount = cursor.rowcount
                        debug(f\"[{methodNm}] Standard inserted: \" + str(successCount) + \" rows\")    
                    except psycopg2.Error as e:
                        piStat = \"E\"
                        errorCount = totalRows
                        errMsg = f\"[{methodNm}] Standard Insert ERROR: \" + str(e)
                        ifData.errorMsg = errMsg              
                        debug(errMsg)
                        raise
                
                    # Commit
                    debug(f\"[{methodNm}] Committing transaction...\")
                    conn.commit()
                    debug(f\"[{methodNm}] Commit SUCCESS\")
                    
                else:
                    debug(f\"[{methodNm}] Standard list is empty - skipping insert\")
            
            except psycopg2.Error as e: 
                piStat = \"E\"
                ifData.resultCode = \"E\"
                errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
                ifData.errorMsg = errMsg
                debug(errMsg)
                
                if conn: 
                    debug(f\"[{methodNm}] Rolling back transaction...\")
                    conn.rollback()
                    debug(f\"[{methodNm}] Transaction rolled back\")
                errorCount = itemCount
                
            except Exception as e: 
                piStat = \"E\"
                ifData.resultCode = \"E\"
                errMsg = f\"[{methodNm}] Error: \" + str(e)
                ifData.errorMsg = errMsg
                debug(errMsg)
                #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
                
                if conn: 
                    debug(f\"[{methodNm}] Rolling back transaction...\")
                    conn.rollback()
                    debug(f\"[{methodNm}] Transaction rolled back\")
                errorCount = itemCount
                
            finally: 
                if cursor is not None: 
                    debug(f\"[{methodNm}] Closing cursor...\")
                    cursor.close()
                if conn is not None: 
                    debug(f\"[{methodNm}] Closing connection...\")
                    conn.close()
                debug(f\"[{methodNm}] Database resources cleaned up\")
    
    except Exception as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] Unexpected Error: \" + str(e)
        ifData.errorMsg = errMsg
        debug(errMsg)
        #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
    
    # 최종 로그 처리
    if piStat == \"E\":
        #ifData.errorMsg = ifData.resultMsg
        ifData.resultMsg = \"Database Error - 성공: {printIntPrettyFormat(successCount)} 실패: {printIntPrettyFormat(errorCount)}\"
        debug(f\"[{methodNm}] piStat = E → I/F 로그 실패 처리\")
    else: 
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows)} 건 처리\"
        debug(f\"[{methodNm}] piStat = S → I/F 로그 성공 처리\")
    debug(f\"[{methodNm}] {ifData.resultMsg}\")
    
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
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}