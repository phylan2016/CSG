{
  "Key": "DR1766964561990",
  "Name": "PYM_DMIF013",
  "Type": "Python Module",
  "Version": 15,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import time
import inspect
from datetime import datetime
import json
#import traceback
import re
import psycopg2
from psycopg2.extras import execute_values
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom


from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ResMatClaInfoSet
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# ==================== DM-IF013 자재 특성치 수신(Material Characteristic) Python ====================
def processDMIF013_Python(wflNm, instanceNm, piCode, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name
    
    
    # 초기화
    strBody = baBody.decode(\"UTF-8\")
    piStat = \"S\"
    rows = 0; totalRows = 0; successCount = 0; errorCount = 0
    errMsg = None

    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")

    debug(f\"[{methodNm}] START | instanceNm: \" + str(instanceNm))

    # I/F Log 관련값 세팅
    \"\"\"
    ifData = IfData_TI()
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode     = piCode
    ifData.baseYM     = reqDttm[:6]
    ifData.reqTime    = reqDttm
    ifData.resultCode = \"S\"
    ifData.resultMsg  = \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    # response body JSON 파싱
    udr = ResMatClaInfoSet()
    udr = setCreateResUdr(strBody, udr);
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
        errMsg  = \"JSON Parse Error or No Data\"
        ifData.errorData = strBody
    else: 
        items = udr.d.results
        itemCount = len(items)
        debug(f\"[{methodNm}] 처리할 아이템 수: \" + str(itemCount))
        
        # MatClaInfoSet 데이터 리스트 구성
        matClanInfo_lst = []
        for item in items:
            matClanInfo_lst.append((
                item.Matnr, item.Atnam, item.Atwrt, item.Atbez, item.Lvorm, 
                ifData.piCode, \"S\", piDate, piTime
            ))

        debug(f\"[{methodNm}] List building completed - matClanInfo_lst: \" + str(len(matClanInfo_lst)))
        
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
            if matClanInfo_lst:
                totalRows = len(matClanInfo_lst)
                debug(f\"[{methodNm}] Starting Material Characteristic Insert or update...\")
                
                try:
                    execute_values(cursor, SQL_DMIF013, matClanInfo_lst, page_size=1000)
                    successCount = successCount + cursor.rowcount
                    debug(f\"[{methodNm}] Material inserted: \" + str(successCount) + \" rows\")    
                except psycopg2.Error as e:
                    piStat = \"E\"
                    errorCount = totalRows
                    errMsg = f\"[{methodNm}] Material Insert ERROR: \" + str(e)
                    debug(errMsg)
                    saveIFErrLog(None, instanceNm, piCode, piStat, errMsg)
                    raise
    \t\t\t\t
    \t\t# Commit
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            debug(f\"[{methodNm}] Commit SUCCESS\")

        except psycopg2.Error as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
                errorCount = itemCount
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] Error: \" + str(e)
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

    if piStat == \"E\": 
        ifData.resultCode = piStat   
        ifData.resultMsg = errMsg
        debug(errMsg)
        #ifData.resultMsg = \"Database Error - 성공: {printIntPrettyFormat(successCount)} 실패: {printIntPrettyFormat(errorCount)}\"
        debug(f\"[{methodNm}] piStat = E → I/F 로그 실패 처리\")
    else: 
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows)} 건 처리\"
        debug(f\"[{methodNm}] piStat = S → I/F 로그 성공 처리\")
    
    ifData.resData = strBody
    rtn = saveIfLog(ifData)
    
    #debug(f\"[{methodNm}] saveIfLog 결과: \" + str(rtn) + \" | traceID: \" + str(ifData.traceID))
    debug(f\"[{methodNm}] END | instanceNm: \" + instanceNm + \" | 최종 상태: \" + piStat)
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