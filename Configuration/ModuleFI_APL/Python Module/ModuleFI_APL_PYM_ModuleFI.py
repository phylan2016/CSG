{
  "Key": "DR1757652379717",
  "Name": "PYM_ModuleFI",
  "Type": "Python Module",
  "Version": 7,
  "Folder": "ModuleFI_APL",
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

from apl.Common_APL.APL_Func_Audit import *
from apl.Common_APL.APL_Constraints import *
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from python.ModuleFI_APL.PYM_FI00260 import *;


def procModuleFI_Provider(wflNm, instanceNm, piCode, req):
    errMsg = None
    processedRC = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        #if req.path == \"/DR/FI/SalarySet\":
        if piCode == \"FI00260\":
            #piCode = \"FI00260\"
            processedRC = procFI00260_Python(wflNm, instanceNm, piCode, req)
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        response = setCreateResponse()
        response.statusCode = 400;
        body = { \"resMsg\": errMsg }
        response.body = json.dumps(body, indent=4)
        req.response = response
        processedRC = req
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)

    return processedRC",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}