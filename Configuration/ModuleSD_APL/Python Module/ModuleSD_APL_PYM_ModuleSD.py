{
  "Key": "DR1758693348126",
  "Name": "PYM_ModuleSD",
  "Type": "Python Module",
  "Version": 15,
  "Folder": "ModuleSD_APL",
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
from python.ModuleSD_APL.PYM_SD_I_140 import *
from python.ModuleSD_APL.PYM_SD_I_141 import *
from python.ModuleSD_APL.PYM_SD_I_131 import *


# consumer WFL에서 호출
def processRes(wflNm, instanceNm, piCode, resCode, baBody):
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"SD-1-140\":
            processSD_I_140_Python(wflNm, instanceNm, piCode, resCode, baBody) # SD-1-140 Mercury의 UCC와 ERP의 SO(PO) 전송
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)


def procModuleSD_Provider(wflNm, instanceNm, piCode, req):
    processedRC = None
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"SD-I-141\":
            # procDMSDIF141_Python 직접 호출
            processedRC = processSD_I_141_Python(wflNm, instanceNm, piCode, req.body, req)
        elif piCode == \"SD-I-131\":
            # procDMSDIF131_Python 직접 호출
            processedRC = processSD_I_131_Python(wflNm, instanceNm, piCode, req.body, req)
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

    return processedRC
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}