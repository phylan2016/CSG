{
  "Key": "DR1775109610864",
  "Name": "PYM_APSIF0046",
  "Type": "Python Module",
  "Version": 22,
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
from ultra.openapi.ModuleAPS.OpenApiAPS import ReqWcInfoSet
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# ==================== APS-IF000046 Work Center Calendar Form APS I/F ====================
\"\"\"
ASP Data를 SAP로 전송 후 전송 성공여부에 따라
APS Table Update 및 DM Table Insert
\"\"\"

dmExcept = False
apsExcept = False

\"\"\"
PISTAT 값 의미 구분
S - PP, DM 모두 전송 성공
P - PP 전송 성공, DM 전송 실패
M - PP 전송 실팰, DM 전송 성공
E - PP, DM 모두 전송 실패
\"\"\"

def getPiStat(sap_sent_rslt, dm_sent_rslt):
    methodNm = inspect.currentframe().f_code.co_name

    piStat = \"E\"

    if sap_sent_rslt :
        piStat = \"S\" if dm_sent_rslt else \"P\"
    else :
        piStat = \"M\" if dm_sent_rslt else \"E\"
        
    debug(f\"[{methodNm}] pi stat = {piStat}\")
    
    return piStat
    

def processAPSIF0046(wflNm, instanceNm, piCode, sap_sent_rslt):
    methodNm = inspect.currentframe().f_code.co_name
    totalRows = 0
    piStat = \"S\"
    
    now = datetime.now()
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")

    debug(f\"[{methodNm}] SAP_SENT_RSLT = {sap_sent_rslt}\")
    
    # I/F Log 관련값 세팅
    \"\"\"
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData = IfData_TI()
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = piStat, \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    try:
        dm_sent_rslt = processAPSIF046_DM(wflNm, instanceNm, piCode)
        
        piStat = getPiStat(sap_sent_rslt, dm_sent_rslt)
        
        ifData.resultCode = piStat

        debug(f\"[{methodNm}] FINAL PI STAT = {piStat}\")

        # 4. DB 처리 (APS Update & MES Insert)
        # APS - PP DB 처리
        if not apsExcept:
            #with py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode) as conAps:
            with py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode) as conAps:
                with conAps.cursor() as curAps:
                    curAps.execute(SQL_APSIF0046_APS_SENT_RSLT_SET, (piStat, \"V\", \"P\"))
                    debug(f\"[{methodNm}] APS - PP Update 성공: {curAps.rowcount}건\")
        
    except Exception as e:
        errMsg = f\"[{methodNm}] Critical Error: {str(e)}\"
        piStat = getPiStat(sap_sent_rslt, False)
        ifData.resultCode = \"E\"
        ifData.errorMsg = errMsg
        ifData.resultMsg = f\"Error: {str(e)[:300]}\"
        debug(errMsg)
        ##debug(traceback.format_exc())
    
    finally:
        # 5. 최종 로그 저장
        if piStat == \"S\":
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows)} 건 처리\"
        
#        ifData.resData = strBody
        saveIfLog(ifData)
        debug(f\"[{methodNm}] END | 최종상태: {piStat}\")
                        
    return


def processAPSIF046_DM(wflNm, instanceNm, piCode):
    methodNm = inspect.currentframe().f_code.co_name
    debug(f\"[{methodNm}] START\")

    conAps = None
    conMes = None
    curAps = None
    curMes = None
    totalRows = 0
    piStat = \"S\"
    dm_sent_rslt = False
    now = datetime.now()

    # I/F Log 관련값 세팅
    \"\"\"
    ifData = IfData_TI()
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = piStat, \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")

    try:

        # MES DB 처리
        #conAps = py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode)
        conAps = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode)
        debug(f\"[{methodNm}] APS DB Connection SUCCESS\")

        curAps = conAps.cursor()
         
        # [SELECT] 데이터 수집 (SQL_APS_ROH_SEND_GET는 사전에 정의된 상수로 가정)
        curAps.execute(SQL_APSIF0046_APS_DM_GET, (\"V\", \"P\"))
        rows = curAps.fetchall()
        
        if not rows:
            debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")
            dm_sent_rslt = True
            return  dm_sent_rslt

        debug(f\"[{methodNm}] APS Data {len(rows)} rows Fetched\")

        insert_list = [( r[0],  r[1], r[2], r[3],
              r[4], r[5], r[6], r[7],
              r[8], r[9], piCode, \"S\", piDate, piTime) for r in rows]
#        insert_list = [( r, piCode, \"S\", piDate, piTime) for r in rows]

        dupList = list({(r[0], r[2]): (r[0], r[2]) for r in rows}.values())
        dupList.sort()
        debug(f\"destination to clear = {dupList}\")
        
        try:
            #conMes = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            conMes = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            debug(f\"[{methodNm}] MES DB Connection SUCCESS\")
            curMes = conMes.cursor()

            # PostgreSQL 과거 데이터 선 삭제
            debug(f\"[{methodNm}] DM Old Data Clear Begin\")
            execute_values(curMes, SQL_APSIF0046_DM_CLEAR, dupList)
            totalRows = len(curMes.fetchall())
            debug(f\"[{methodNm}] DM Old Data {totalRows} rows Cleared\")
            
            # PostgreSQL 데이터 이관
            debug(f\"[{methodNm}] DM New Data Insert\")
            execute_values(curMes, SQL_APSIF0046_DM_SET, insert_list)

            totalRows = len(insert_list)
            debug(f\"[{methodNm}] DM {totalRows} rows Insert/Update\")
            conMes.commit() 
        except Exception as e:
            errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
            dm_sent_rslt = False
            dmExcept = True
            ifData.resultCode = \"E\"
            ifData.errorMsg = errMsg
            piStat = ifData.resultCode
            ifData.resultMsg = str(e)
            debug(errMsg)
            if conMes:
                conMes.rollback()

        finally:
            if conMes:
                if curMes:
                    curMes.close()
                conMes.close()
            

    except Exception as e:
        dm_sent_rslt = False
        apsExcept = True
        ifData.resultCode = \"E\"
        piStat = ifData.resultCode
        ifData.resultMsg = str(e)
        debug(f\"[{methodNm}] CRITICAL ERROR: {str(e)}\")
        if conMes:
            conMes.rollback()

    finally:
        dm_sent_rslt = True if piStat == \"S\" else False
        
        if conAps:
            if curAps:
                curAps.close()
            conAps.close()

        
    # 7. 최종 인터페이스 로그 저장
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")

    debug(f\"[{methodNm}] DM Sent Result = {dm_sent_rslt}\")
    
    return dm_sent_rslt",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}