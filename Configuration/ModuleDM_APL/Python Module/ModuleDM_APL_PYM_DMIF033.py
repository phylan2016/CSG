{
  "Key": "DR1793942019245",
  "Name": "PYM_DMIF033",
  "Type": "Python Module",
  "Version": 1,
  "Folder": "ModuleDM_APL",
  "Owner": "boyoung",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import json
import math
from datetime import date, datetime

import python.Database_APL.PYM_DBConn_Custom as py_custom
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.Common_APL.APL_Constants import *
from apl.ModuleDM_APL.APL_SQL_Functions import *


def _dmif033_string(value):
    if value is None:
        return None
    if isinstance(value, (date, datetime)):
        return value.strftime(\"%Y%m%d\")
    return str(value)


def _dmif033_number(value):
    if value is None:
        return None
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(\"Non-finite quantity in Shortage Summary\")
    return result


def processDMIF033_Python(wflNm, instanceNm, piCode, req):
    response = setCreateResponse()
    response.headers[\"Content-Type\"] = [\"application/json; charset=UTF-8\"]
    ifData = createIFData(wflNm, instanceNm, piCode)
    conMes = None
    curMes = None
    status = 400
    message = \"sumDate is required and must be a non-empty string.\"
    data = []

    try:
        parameters = getattr(req, \"parameters\", None)
        sumDate = parameters.get(\"sumDate\", None) if parameters is not None else None
        if req.method != \"GET\":
            message = \"Use GET with the sumDate query parameter.\"
        elif isinstance(sumDate, str) and sumDate.strip():
            sumDate = sumDate.strip()
            # 5. PostgreSQL MES DB 연결
            conMes = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            curMes = conMes.cursor()
            # psycopg2 uses %s instead of the Oracle-style :V_P_DATE.
            curMes.execute(SQL_DMIF033_SEL, (sumDate,))
            rows = curMes.fetchall()
            for row in rows:
                data.append({
                    \"sumDate\": _dmif033_string(row[0]),
                    \"dyseqDate\": _dmif033_string(row[1]),
                    \"poId\": _dmif033_string(row[2]),
                    \"lineCd\": _dmif033_string(row[3]),
                    \"werks\": _dmif033_string(row[4]),
                    \"workCenter\": _dmif033_string(row[5]),
                    \"matnr\": _dmif033_string(row[6]),
                    \"poQty\": _dmif033_number(row[7]),
                    \"dyseqQty\": _dmif033_number(row[8]),
                    \"dyseqShortageQty\": _dmif033_number(row[9]),
                    \"dyseqYieldQty\": _dmif033_number(row[10]),
                    \"dyseqRemainQty\": _dmif033_number(row[11]),
                })
            status = 200
            message = \"SUCCESS\" if data else \"No data found.\"
    except Exception as exc:
        status = 500
        message = \"Failed to retrieve Shortage Summary.\"
        ifData.errorMsg = (
            \"[processDMIF033_Python] \"
            + type(exc).__name__
            + \": \"
            + str(exc)
        )
        data = []
        debug(ifData.errorMsg)
    finally:
        # Cleanup failures must not discard the prepared HTTP response.
        for resource in (curMes, conMes):
            if resource is not None:
                try:
                    resource.close()
                except Exception as exc:
                    debug(\"[processDMIF033_Python] Cleanup error: \" + str(exc))

    response.statusCode = status
    response.body = json.dumps({\"resMsg\": message, \"data\": data}, ensure_ascii=False, allow_nan=False)
    req.response = response
    ifData.resultCode = \"S\" if status == 200 else \"E\"
    ifData.resultMsg = \"SUCCESS : \" + str(len(data)) + \" rows\" if status == 200 else message
    try:
        saveIfLog(ifData)
    except Exception as exc:
        debug(\"[processDMIF033_Python] saveIfLog error: \" + str(exc))
    return req
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": ""
}