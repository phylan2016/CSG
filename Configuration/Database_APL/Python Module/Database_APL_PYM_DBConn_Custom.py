{
  "Key": "DR1781502926574",
  "Name": "PYM_DBConn_Custom",
  "Type": "Python Module",
  "Version": 13,
  "Folder": "Database_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import python.Common_APL.PYM_Func_Common  as py_comm
import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import json
import traceback
import re
import inspect

from apl.Common_APL.APL_Func_Common import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.System_Dependency import *


# 기능: 현재 워크플로 이름과 PI 코드로 대체 DB명을 조회한다.
# 참조: Configuration/Common_APL/APL Code/Common_APL.System_Dependency의 changeToOtherDBName()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Common의 getWfFolderName() , getWfInstanceName() , getWfName()
def changeDBName(dbType, dbName, piCode):
    str = None

    fullName = mimGet(\"Workflow\", \"Workflow Name\")
    mdlName = getWfFolderName(fullName)
    wflName = getWfName(fullName)
    instName = getWfInstanceName(fullName)

    debug(f\"full name = {fullName}, module name = {mdlName}, work flow name = {wflName}, instance name = {instName}\")
    
    # Common > APL > System_Dependency 내 Method 호출
    str = changeToOtherDBName(mdlName, wflName, instName, piCode)
    
    return str



# Python에서 Oracle 11g 이하 버전에 DB 접속 할 때 Oracle Thick Mode를 활용해야 하므로,
# Oracle Thick 접속 방식의 DB 정보를 가져오는 함수
# 기능: JDBC 문자열을 사용자·비밀번호·접속 주소로 분리해 Oracle Thick 연결 정보로 반환한다.
# 참조: Configuration/Database_APL/APL Code/Database_APL.APL_DBConn_Custom의 getJdbcConnStr()
def getJDBCThickMode(system, bukrs, piCode = None):
    dbconn = []
    
    jdbc_string = getJdbcConnStr(system, bukrs, piCode)

    items = jdbc_string.split(\"@\")

    if len(items) > 1:
        id = items[0].split(\"/\")
        if len(id) > 1:
            user = id[0]
            passwd = id[1]
            connstr = items[1]
            #debug(user)
            #debug(passwd)
            #debug(connstr)    
    
            dbconn.append(user)
            dbconn.append(passwd)
            dbconn.append(connstr)
            #debug(dbconn)
        else :
            debug(f\"{id} could not split with /\")
    else :
        debug(f\"{items} could not split with @\")

    return dbconn


# 기능: 필요하면 MES를 대체 DB명으로 바꾼 뒤 Python 공통 DB 접속 함수를 호출한다.
# 참조: Configuration/Database_APL/Python Module/Database_APL.PYM_DBConn_Custom의 changeDBName()
# 참조: Configuration/Common_APL/Python Module/Common_APL.PYM_Func_Common의 get_db_connection()
def getDbConnStr(dbType, dbName, piCode = None, throwable=True):
    methodNm = inspect.currentframe().f_code.co_name
    
    # customized area begin
    str = changeDBName(dbType, dbName, piCode) if dbName == CONST_MES else None;
    # customized area end

    if str is not None and str != \"\":
        debug(f\"change db name to {str}\")
        dbName = str;

    conn = py_comm.get_db_connection(dbType, dbName, piCode, throwable);

    return conn
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}