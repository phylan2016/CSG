{
  "Key": "DR1782118713244",
  "Name": "PYM_WorkflowSet_Common",
  "Type": "Python Module",
  "Version": 8,
  "Folder": "Common_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
from apl.Common_APL.APL_WorkflowSet_Common import * 
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.System_Dependency import *

# 기능: 현재 워크플로 이름을 분석하고 추적 설정에 따라 데이터를 로깅한다.
# 참조: Configuration/Common_APL/APL Code/Common_APL.System_Dependency의 getTraceSet()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Common의 getWfFolderName()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Common의 getWfInstanceName()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Common의 getWfName()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_WorkflowSet_Common의 loggingData()
def pythonLogData(piCode, title, data):
    traceData = getTraceSet()
    
    fullName = mimGet(CONST_WORKFLOW, CONST_WORKFLOW_NAME)
    mdlName = getWfFolderName(fullName)
    wflName = getWfName(fullName)
    instName = getWfInstanceName(fullName)

    loggingData(wflName, instName, piCode, title, data if traceData == True else None)
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}