{
  "Key": "DR1762990765972",
  "Name": "PYM_ModuleDM",
  "Type": "Python Module",
  "Version": 26,
  "Folder": "ModuleDM_APL",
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
from apl.Common_APL.APL_Func_Audit import *
from apl.Common_APL.APL_SetHTTP import *
from python.ModuleDM_APL.PYM_DMIF001 import *
from python.ModuleDM_APL.PYM_DMIF002 import *
from python.ModuleDM_APL.PYM_DMIF003 import *
from python.ModuleDM_APL.PYM_DMIF004 import *
from python.ModuleDM_APL.PYM_DMIF005 import *
from python.ModuleDM_APL.PYM_DMIF008 import *
from python.ModuleDM_APL.PYM_DMIF009 import *
from python.ModuleDM_APL.PYM_DMIF010 import *
from python.ModuleDM_APL.PYM_DMIF010T import *
from python.ModuleDM_APL.PYM_DMIF013 import *
from python.ModuleDM_APL.PYM_DMIF015 import *
from python.ModuleDM_APL.PYM_DMIF016 import *
from python.ModuleDM_APL.PYM_DMIF017 import *
from python.ModuleDM_APL.PYM_DMIF020 import *
from python.ModuleDM_APL.PYM_DMIF021 import *
from python.ModuleDM_APL.PYM_DMIF022 import *
from python.ModuleDM_APL.PYM_DMIF023 import *
from python.ModuleDM_APL.PYM_DMIF024 import *
from python.ModuleDM_APL.PYM_DMIF025 import *
from python.ModuleDM_APL.PYM_DMIF026 import *
from python.ModuleDM_APL.PYM_DMIF027 import *
from python.ModuleDM_APL.PYM_DMIF028 import *
from python.ModuleDM_APL.PYM_DMIF029 import *
from python.ModuleDM_APL.PYM_DMIF031 import *
from python.ModuleDM_APL.PYM_DMIF032 import *
from python.ModuleDM_APL.PYM_DMIF033 import *
from python.ModuleDM_APL.PYM_DMIF034 import *
from python.ModuleDM_APL.PYM_DMIF035 import *


# consumer WFL에서 호출
def processRes(wflNm, instanceNm, piCode, rcUDR, resCode, baBody):
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"DM-IF001\":
            processDMIF001_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF001 기능위치 수신
        elif piCode == \"DM-IF002\":
            processDMIF002_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF002 워크센터 수신
        elif piCode == \"DM-IF003\":
            processDMIF003_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF003 설비 마스터 수신
        elif piCode == \"DM-IF005\":
            processDMIF005_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF005 설비 타입 수신       
        elif piCode == \"DM-IF009\":
            processDMIF009_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF009 자재 마스터 수신     
        elif piCode == \"DM-IF010\":
            processDMIF010_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF010 BOM 정보 수신
        elif piCode == \"DM-IF013\":
            processDMIF013_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF013 자재 특성치 수신
        elif piCode == \"DM-IF022\":
            processDMIF022_Python(wflNm, instanceNm, piCode, rcUDR, resCode, baBody) # DM-IF022 Due List - Inbound / Outbound Delivery 전송
        elif piCode == \"DM-IF023\":
            processDMIF023_Python(wflNm, instanceNm, piCode, rcUDR, resCode, baBody) # DM-IF023 Due List - SCO Outbound Delivery 전송
        elif piCode == \"DM-IF020\":
            processDMIF020_Python(wflNm, instanceNm, piCode, resCode, baBody) # DM-IF020 설비 스테이션 가용정보
        elif piCode == \"DM-IF029\":
            processDMIF029_Python(wflNm, instanceNm, piCode, rcUDR, resCode, baBody) # DM-IF029 Vendor List 수신
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)


# Provider WFL에서 호출
def procModuleDM_Provider(wflNm, instanceNm, piCode, req):
    response = None
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing wflNm = {wflNm}, instance name = {instanceNm}, piCode = {piCode}\")

        if piCode == \"DM-IF004\":
            response = processDMIF004_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF008\":
            response = processDMIF008_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF015\":
            response = processDMIF015_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF025\":
            response = processDMIF025_Python(wflNm, instanceNm, piCode, req)
        elif piCode == \"DM-IF026\":
            response = processDMIF026_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF027\":
            response = processDMIF027_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF028\":
            response = processDMIF028_Python(wflNm, instanceNm, piCode, req) 
        elif piCode == \"DM-IF033\":
            response = processDMIF033_Python(wflNm, instanceNm, piCode, req)            
        elif piCode == \"DM-IF034\":
            response = processDMIF034_Python(wflNm, instanceNm, piCode, req)            
        elif piCode == \"DM-IF035\":
            response = processDMIF035_Python(wflNm, instanceNm, piCode, req)                   
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if response is not None:
        debug(f\"return value = {response}\")

    if errMsg is not None:
        res = setCreateResponse()
        res.statusCode = 400;
        body = { \"resMsg\": errMsg }
        res.body = json.dumps(body, indent=4)
        req.response = res
        response = req
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)

    return response


# Consumer WFL에서 호출
def procModuleDM_Consumer(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, from_date, to_date, werks, filters):
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == 'DM-IF010':
            processDMIF010_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, from_date, to_date, werks, filters)
        elif piCode == 'DM-IF010T':
            processDMIF010T_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, from_date, to_date, werks, filters)
        #elif instanceNm == 'ScrapReturn':
        elif piCode == 'DM-IF024':
            processDMIF024_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, filters)
        elif piCode == 'DM-IF031':
            processDMIF031_Python(wflNm, instanceNm, piCode)            
        elif piCode == 'DM-IF032':
            processDMIF032_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd)
        else:
            errMsg = f\"[{methodNm}] undefined pyton for instance {instanceNm}, picode = {piCode}\"
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"

    if errMsg is not None:
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)


# Consumer_DMC_Basic WFL에서 호출
def procModuleDM_Consumer_DMC_Basic(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime):
    errMsg = None

    try:
        methodNm = inspect.currentframe().f_code.co_name
        debug(f\"[{methodNm}] Processing piCode: \" + piCode)

        if piCode == \"DM-IF016\": # DM-IF016
            processDMIF016_Python(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime)
        elif piCode == \"DM-IF017\": # DM-IF017
            processDMIF017_Python(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime)
        elif piCode == \"DM-IF021\": # DM-IF021
            processDMIF021_Python(wflNm, instanceNm, piCode, url, userNm, userPWD, token, trgtFTime, trgtTTime)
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
  "$Version": 10.1
}