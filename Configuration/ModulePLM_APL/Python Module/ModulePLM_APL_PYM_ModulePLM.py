{
  "Key": "DR1785127000348",
  "Name": "PYM_ModulePLM",
  "Type": "Python Module",
  "Version": 6,
  "Folder": "ModulePLM_APL",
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

from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Constraints import *
from apl.Common_APL.APL_Constants import *
from python.ModulePLM_APL.PYM_APSIF0045 import *
from python.ModulePLM_APL.PYM_PLMIF0003 import *


def procModulePLM_Consumer(wflNm, instanceNm, piCode, url, token):
    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        #if instanceNm == 'PlmResourcePlan': # PLM-IF002
        if piCode == \"APS-IF0045\":
            processAPSIF0045(wflNm, instanceNm, piCode, url, token)
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)



def procModulePLM_Provider(wflNm, instanceNm, piCode, req):
    errMsg = None
    processedRC = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"PLM-IF0003\":
            processedRC = processPLMIF0003_Python(wflNm, instanceNm, piCode, req)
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