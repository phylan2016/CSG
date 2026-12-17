{
  "Key": "DR1785205180031",
  "Name": "PYM_QMIF001",
  "Type": "Python Module",
  "Version": 7,
  "Folder": "ModuleAPS_APL",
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
import json
##import traceback
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom


from psycopg2.extras import execute_values
from datetime import datetime

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleAPS_APL.APL_SQL_Functions import *
from psycopg2.extras import execute_batch
#from apl.ModuleAPS_APL.APL_SetRespAPS import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *



def processQMIF001(wflNm, instanceNm, piCode):
    methodNm = inspect.currentframe().f_code.co_name
    totalRows = 0
    piStat = \"S\"
    
    now = datetime.now()
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")

    # I/F Log 관련값 세팅
    \"\"\"
    ifData = IfData_TI()
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = piStat, \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    conMes = None
    curMes = None
    try:
        conMes = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
        debug(f\"[{methodNm}] MES DB Connection SUCCESS\")
        curMes = conMes.cursor()
        curMes.execute(SQL_QMIF001_GET, \"R\")
        rows = curMes.fetchall()

        if not rows:
            debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")
        else:
            debug(f\"[{methodNm}] MES Data {len(rows)} rows Fetched\")

            insert_list = [( r[0],  r[1], r[2], r[3],
                  r[4], r[5], r[6], r[7], 
                  piStat, piDate, piTime) for r in rows]

            conAps = None
            curAps = None
            try:
                conAps = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode)
                debug(f\"[{methodNm}] APS DB Connection SUCCESS\")
                curAps = conAps.cursor()

                # PostgreSQL 과거 데이터 선 삭제
                \"\"\"
                dupList = list({(r[0], r[2]): (r[0], r[2]) for r in rows}.values())
                dupList.sort()
                debug(f\"destination to clear = {dupList}\")
        
                debug(f\"[{methodNm}] APS Old Data Clear Begin\")
                execute_values(curAps, SQL_QMIF001_CLEAR, dupList)
                totalRows = curAps.rowcount
                debug(f\"[{methodNm}] APS Old Data {totalRows} rows Cleared\")
                \"\"\"

                # PostgreSQL 데이터 이관
                debug(f\"[{methodNm}] APS New Data Insert\")
                execute_values(curAps, SQL_QMIF001_INSERT, insert_list)
                totalRows = curAps.rowcount
        #        debug(f\"[{methodNm}] APS New Data {totalRows} rows Inserted\")
                conAps.commit() 

            except Exception as e:
                piStat = \"E\"
                errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
                ifData.resultCode = piStat
                ifData.errorMsg = errMsg
                ifData.resultMsg = str(e)
                debug(errMsg)
                if conAps:
                    conAps.rollback()

            finally:
                if curAps:
                    curAps.close()
                if conAps:
                    conAps.close()

            debug(f\"[{methodNm}] Update DM Table with Result = {piStat}\")
            update_list = [
                (
                    piCode, piStat, piDate, piTime,
                    (r[0], r[1], r[2], r[3], r[4], r[5])
                )
                for r in rows
            ]

            execute_batch(curMes, SQL_QMIF001_SET, update_list, page_size=1000)
            conMes.commit() 
    except Exception as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.resultMsg = str(e)
        debug(f\"[{methodNm}] CRITICAL ERROR: {str(e)}\")
        if conMes:
            conMes.rollback()

    finally:
        # 5. 최종 로그 저장
        if piStat == \"S\":
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows)} 건 처리\"

        if curMes:
            curMes.close()
        if conMes:
            conMes.close()

        
    # 7. 최종 인터페이스 로그 저장
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")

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