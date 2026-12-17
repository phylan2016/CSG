{
  "Key": "DR1785121132525",
  "Name": "PYM_ModuleEX",
  "Type": "Python Module",
  "Version": 6,
  "Folder": "ModuleEX_APL",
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

from apl.Common_APL.APL_Constraints import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Common_APL.APL_Constraints import *
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from python.ModuleEX_APL.PYM_EXIF002 import *
from python.ModuleEX_APL.PYM_EXIF006 import *
from python.ModuleEX_APL.PYM_EXIF007 import *
from python.ModuleEX_APL.PYM_EXIF014 import *
from python.ModuleEX_APL.PYM_EXIF015 import *
from python.ModuleEX_APL.PYM_IMIF001 import *
from python.ModuleEX_APL.PYM_IMIF002 import *
from python.ModuleEX_APL.PYM_IMIF004 import *
from python.ModuleEX_APL.PYM_IMIF005 import *


def procModuleEX_Provider(wflNm, instanceNm, piCode, rc):
    processedRC = None
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        #if rc.path == \"/DR/EX/TradePotal\":
        if piCode == \"EX-IF002\":
            #piCode = \"EX00100\"
            processedRC = procModuleEXIF002_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/EX/TradeAppPcr\":
        elif piCode == \"EX-IF006\":
            #piCode = \"EX-IF006\"
            processedRC = procModuleEX_IF006_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/EX/TradeOanego\":
        elif piCode == \"EX-IF007\":
            #piCode = \"EX-IF007\"
            processedRC = procModuleEX_IF007_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/EX/CustomsDeclSend\":
        elif piCode == \"EX-IF014\":
            #piCode = \"EX-IF014\"
            processedRC = procModuleEX_IF014_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/EX/CustomsDeclRecv\":
        elif piCode == \"EX-IF015\":
            #piCode = \"EX-IF015\"
            processedRC = procModuleEX_IF015_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/IM/TradeJaepumM\":
        elif piCode == \"IM-IF001\":
            #piCode = \"IM-IF001\"
            processedRC = procModuleIM_IF001_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/IM/TradeBundutyM\":
        elif piCode == \"IM-IF002\":
            #piCode = \"IM-IF002\"
            processedRC = procModuleIM_IF002_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/IM/TradeJajaeM\":
        elif piCode == \"IM-IF004\":
            #piCode = \"IM-IF004\"
            processedRC = procModuleIM_IF004_Python(wflNm, instanceNm, piCode, rc)
        #elif rc.path == \"/DR/IM/TradeExpmst\":
        elif piCode == \"IM-IF005\":
            #piCode = \"IM-IF005\"
            processedRC = procModuleIM_IF005_Python(wflNm, instanceNm, piCode, rc)
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        response = setCreateResponse()
        response.statusCode = 400;
        body = { \"resMsg\": errMsg }
        response.body = json.dumps(body, indent=4)
        rc.response = response
        processedRC = rc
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
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}