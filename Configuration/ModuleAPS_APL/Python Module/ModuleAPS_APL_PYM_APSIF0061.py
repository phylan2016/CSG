{
  "Key": "DR1784106547625",
  "Name": "PYM_APSIF0061",
  "Type": "Python Module",
  "Version": 11,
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
from collections import Counter

from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleAPS_APL.APL_SQL_Functions import *
from psycopg2.extras import execute_batch
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


dmExcept = False
apsExcept = False


def processAPSIF0061(wflNm, instanceNm, piCode):
    methodNm = inspect.currentframe().f_code.co_name
    totalRows = 0
    conAps = None
    conMes = None
    curAps = None
    curMes = None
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

    debug(f\"[{methodNm}] START\")

    try:
        # MES DB 처리
        conMes = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
        debug(f\"[{methodNm}] MES DB Connection SUCCESS\")

        curMes = conMes.cursor()
         
        curMes.execute(SQL_APSIF0061_GET, \"R\")
        rows = curMes.fetchall()
        
        if not rows:
            debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")
        else:
            debug(f\"[{methodNm}] MES Data {len(rows)} rows Fetched\")

            insert_list = [( r[0],  r[1], r[2], r[3], r[4], 
                  r[5], r[6], r[7], r[8], r[9], r[10],
                  #[2026.10.20 16:16] APS 요청으로 piStat 값을 \"R\"로 고정함
                  piCode, \"R\", piDate, piTime) for r in rows] 

            # key: (defect_no, matnr)
            #counter = Counter((row[0], row[1]) for row in rows)
            keys = list({(row[0], row[1]) for row in rows})
            debug(f\"key list = {keys}\")

            try:
                conAps = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode)
                debug(f\"[{methodNm}] MES DB Connection SUCCESS\")
                curAps = conAps.cursor()

                # PostgreSQL 데이터 이관
                debug(f\"[{methodNm}] APS New Data Insert/Update\")
                execute_values(curAps, SQL_APSIF0061_UPSERT, insert_list)
                totalRows = curAps.rowcount
                conAps.commit() 

            except Exception as e:
                errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
                dm_sent_rslt = False
                dmExcept = True
                piStat = \"E\"
                ifData.resultCode = piStat
                ifData.errorMsg = errMsg
                ifData.resultMsg = str(e)
                debug(errMsg)

            finally:
                if conAps:
                    if curAps:
                        curAps.close()
                    conAps.close()
            
                # defect_no key를 tuple로 생성
                update_list = [(piCode, piStat, piDate, piTime, (r[0])) for r in rows]

                # PostgreSQL 결과 업데이트
                debug(f\"[{methodNm}] QM Update Result Set\")
                execute_batch(curMes, SQL_APSIF0061_SET, update_list, page_size=1000)
                #debug(f\"[{methodNm}] QM - APS Insert/Update 성공: {curMes.rowcount}건\")
                conMes.commit() 
            
    except Exception as e:
        dm_sent_rslt = False
        apsExcept = True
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

        if conMes:
            if curMes:
                curMes.close()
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
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}