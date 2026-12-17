{
  "Key": "DR1775109387685",
  "Name": "PYM_ModuleAPS",
  "Type": "Python Module",
  "Version": 23,
  "Folder": "ModuleAPS_APL",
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
from apl.Common_APL.APL_SetHTTP import *
from python.ModuleAPS_APL.PYM_PLMIF002 import *
from python.ModuleAPS_APL.PYM_APSIF0033 import *
from python.ModuleAPS_APL.PYM_APSIF0046 import *
from python.ModuleAPS_APL.PYM_APSIF0050 import *
from python.ModuleAPS_APL.PYM_APSIF0058 import *
from python.ModuleAPS_APL.PYM_APSIF0060 import *
from python.ModuleAPS_APL.PYM_APSIF0061 import *
from python.ModuleAPS_APL.PYM_APSIF0065 import *
from python.ModuleAPS_APL.PYM_APSIF0067 import *
from python.ModuleAPS_APL.PYM_APSIF0068 import *
# from python.ModuleAPS_APL.PYM_APSIF0070 import *
from python.ModuleAPS_APL.PYM_APSIF0072 import *
from python.ModuleAPS_APL.PYM_EP_I_010 import *
from python.ModuleAPS_APL.PYM_QMIF001 import *
from apl.Common_APL.APL_Func_Common import *

# provider WFL에서 호출
def procModuleAPS_Provider(wflNm, instanceNm, piCode, params):
    # default response UDR 
    response = None
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"PLM-IF002\":
            debug(f\"[{methodNm}] Processing piCode: \" + piCode)
            response = processPLMIF002(wflNm, instanceNm, piCode, params) 
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, piCode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        response = setCreateResponse()
        response.statusCode = 400;
        body = { \"resMsg\": errMsg }
        response.body = json.dumps(body, indent=4)
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)

    return response


def processResWithSapSentRslt(wflNm, instanceNm, piCode, sap_sent_rslt):
    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        #if instanceNm.startswith(\"WcInfoSet\"):
        if piCode == \"APS-IF0046\":
            return processAPSIF0046(wflNm, instanceNm, piCode, sap_sent_rslt) # APS-IF046 Work Center Calendar Form APS I/F
        else:
            debug(f\"[{methodNm}] undefined pyton for instance {instanceNm}, piCode = {piCode}\")
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)

\"\"\"
def processDBtoDB(wflNm, instanceNm, piCode):
    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        #if instanceNm.startswith(\"WcInfoSet\"):
        if piCode == \"APS-IF0061\":
            return processAPSIF0061(wflNm, instanceNm, piCode)
        else:
            debug(f\"[{methodNm}] undefined pyton for instance {instanceNm}, piCode = {piCode}\")
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)
\"\"\"


# Consumer WFL에서 호출
def procModuleAPS_Consumer(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client):
    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == 'APS-IF0033':
            processAPSIF0033(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == \"APS-IF0050\":
            processAPSIF0050(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'APS-IF0058':
            processAPSIF0058(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'APS-IF0060':
            processAPSIF0060(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'APS-IF0061':
            processAPSIF0061(wflNm, instanceNm, piCode)
        elif piCode == 'APS-IF0067':
            processAPSIF0067(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'APS-IF0068':
            processAPSIF0068(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
#        elif piCode == 'APS-IF0070':
#            processAPSIF0070(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'APS-IF0072':
            processAPSIF0072(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'EP-I-010':
            processEP_I_010(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client)
        elif piCode == 'QM-IF001':
            processQMIF001(wflNm, instanceNm, piCode)
        else:
            debug(f\"[{methodNm}] undefined pyton for instance {instanceNm}, piCode = {piCode}\")
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)



# Consumer_DMC_Basic WFL에서 호출
def procModuleAPS_Consumer_APS_Basic(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime):
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"APS-IF0065\":
            processAPSIF0065_Python(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime)
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
            debug(errMsg)
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)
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