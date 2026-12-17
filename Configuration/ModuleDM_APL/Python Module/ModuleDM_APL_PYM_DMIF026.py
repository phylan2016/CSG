{
  "Key": "DR1785478357920",
  "Name": "PYM_DMIF026",
  "Type": "Python Module",
  "Version": 10,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "from fastapi import FastAPI, Query
from fastapi import HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json
import inspect

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
import python.Common_APL.PYM_Func_Common  as py_comm
from apl.Common_APL.APL_Constants import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
import python.Database_APL.PYM_DBConn_Custom  as py_custom


def processDMIF026_Python(wflNm, instanceNm, piCode, req):
    now = datetime.now()
    piTime = now.strftime('%H%M%S')
    piStat = \"R\"
    methodNm = inspect.currentframe().f_code.co_name
    data = {}

    debug(f\"[{methodNm}] start....\")

    parameters = req.parameters
    # I/F Audit 정보 설정
    \"\"\"
    ifData = IfData_TI()
    req_dttm_full = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-3]  # 밀리초 3자리    piDate = now.strftime('%Y%m%d')
    ifData.traceID = req_dttm_full[:8] + getTraceID()
    ifData.piCode = piCode
    ifData.baseYM = req_dttm_full[:6]
    ifData.reqTime = req_dttm_full
    ifData.resultCode = \"S\"
    ifData.resultMsg = \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    # parameters에서 offset 및 limit 추출
    plant = parameters.get('plant', None)
    work_center = parameters.get('work_center', None)
    
    # default response UDR 
    response = setCreateResponse()
    
    conn = None
    cursor = None
    try:
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
        cursor = conn.cursor()

        cursor.execute(SQL_DMIF026_FUNC, ( plant, work_center, \"DR\"))
        conn.commit()
        data = cursor.fetchone()[0]
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


    if piStat == \"E\":
        response.statusCode = 500
        ifData.resultCode = piStat
        ifData.resultMsg = errMsg
        ifData.errorData = parameters
        #ifRtn.rtnMsg = errMsg
        data = {\"resMsg\": errMsg}
        debug(errMsg)

    # 7. 최종 인터페이스 로그 저장
    ifData.resData = data
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")
    
    response.body = json.dumps(data)
    #debug(f\"json => {response.body}\")
    req.response = response

    return req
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