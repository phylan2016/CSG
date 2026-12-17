{
  "Key": "DR1775006105144",
  "Name": "PYM_ModuleCO",
  "Type": "Python Module",
  "Version": 9,
  "Folder": "ModuleCO_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import inspect
import python.Common_APL.PYM_Func_Common  as py_comm

from python.ModuleCO_APL.PYM_CO_I_030 import *
from python.ModuleCO_APL.PYM_CO_I_040 import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *

# provider WFL에서 호출
def procModuleCO_Provider(wflNm, instanceNm, piCode, rcUDR):
    response = None
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"CO-I-030\":
            response = processCO_I_030(wflNm, instanceNm, piCode, rcUDR) # COIF030 코스트센터 마스터
        elif piCode == \"CO-I-040\":
            response = processCO_I_040(wflNm, instanceNm, piCode, rcUDR) # COIF040 코스트센터 부서 매핑
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        res = setCreateResponse()
        res.statusCode = 400;
        res.headers = {\"Content-Type\": [\"application/json\"]}
        body = { \"resMsg\": errMsg }
        res.body = json.dumps(body, indent=4)
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        rcUDR.response = res
        response = rcUDR
        debug(errMsg)

    return response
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