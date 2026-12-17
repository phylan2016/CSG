{
  "Key": "DR1761889379784",
  "Name": "PYM_IMIF002",
  "Type": "Python Module",
  "Version": 32,
  "Folder": "ModuleEX_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import oracledb as cx_Oracle
import time
import json
#import traceback
import inspect
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleEX_APL.APL_SQL_Functions import *
from ultra.openapi.ModuleEX.OpenApiEX import ReqTradeBundutyM_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime


def procModuleIM_IF002_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    piStat = \"S\"

    debug(\"=\" * 80)
    debug(f\"[{methodNm}] ===== FUNCTION ENTRY =====\")
    debug(\"=\" * 80)
    debug(f\"[{methodNm}] Function called with:\")
    debug(f\"[{methodNm}]   wflNm: {wflNm}\")
    debug(f\"[{methodNm}]   instanceNm: {instanceNm}\")
    debug(f\"[{methodNm}]   piCode: {piCode}\")
    debug(f\"[{methodNm}]   req type: {type(req)}\")

    ifData = createIFData(wflNm, instanceNm, piCode)

    # 변수 초기화
    trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0
    objectNm = \"\"; objectSeq = 0; yyyyMM = \"\"
    
    # 각 테이블별 카운트 초기화
    bunduty_count = 0
    bunitem_count = 0

    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    yyyyMM = startDttm[:6]
    piDate = startDttm[:8]
    piTime = time.strftime(\"%H%M%S\") + \"00\"

    # 요청 데이터 검증
    debug(f\"[{methodNm}] Validating request data...\")
    
    try:
        if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile.\"
            debug(f\"[{methodNm}] No OpenAPIUDR found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)
            
        elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
            debug(f\"[{methodNm}] Invalid OpenAPIUDR data.\")
            return py_comm._set_response(req, ifData, piDate, piTime)

        d = req.openAPIUDR.d
        
        debug(f\"[{methodNm}] Extracting data from UDR...\")
        bunduty_items = getattr(d, 'Bunduty', ReqTradeBundutyM_D()).Items if hasattr(d, 'Bunduty') else []
        bunitem_items = getattr(d, 'Bunitem', ReqTradeBundutyM_D()).Items if hasattr(d, 'Bunitem') else []

        debug(f\"[{methodNm}] Data counts - Bunduty: \" + str(len(bunduty_items)) + 
              \", Bunitem: \" + str(len(bunitem_items)))

        if not any([bunduty_items, bunitem_items]):
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"No data found in any table.\"
            debug(f\"[{methodNm}] No valid data found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)

        # 대상 Database 선택
        debug(f\"[{methodNm}] Getting database info...\")
        #trgtSystem = getDbInfo(CONST_ECIS, \"\")
        trgtSystem = getDbProfile(CONST_ECIS, \"\", piCode)
        
        if not trgtSystem:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Database info not found from getDbInfo.\"
            debug(f\"[{methodNm}] Database info not found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)
        
        debug(f\"[{methodNm}] Target Database: \" + trgtSystem)

        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        reqCnt = len(bunduty_items) + len(bunitem_items)

        bunduty_lst = []
        bunitem_lst = []

        # Bunduty 데이터 리스트 구성
        debug(f\"[{methodNm}] Building Bunduty list...\")
        for item in bunduty_items:
            bunduty_lst.append((
                item.Bunkey, item.Bunscode, item.Bunssano, item.Bunsjus1, item.Bunsjus2,
                item.Bunssang, item.Bunsname, item.Bunycode, item.Bunysano, item.Bunyjus1,
                item.Bunyjus2, item.Bunysang, item.Bunyname, item.Bunhscode, item.Bunydate,
                item.Bunpum01, item.Bunpum02, item.Bunpum03, item.Bunpum04, item.Bunkjgum,
                item.Bunfob, item.Bunmuldan, item.Bunmulyan, item.Buncheck, item.Bungunno,
                item.Bunwrkday, item.Bunuserid, item.Bunwght, item.Bunkjcod
            ))

        # Bunitem 데이터 리스트 구성
        debug(f\"[{methodNm}] Building Bunitem list...\")
        for item in bunitem_items:
            bunitem_lst.append((
                item.Bunkey, item.Bunseqno, item.Bunpumcod, item.Bunscode, item.Bunhscode,
                item.Bunpum01, item.Bunpum02, item.Bunpum03, item.Bunpum04, item.Bunydate,
                item.Bunkjgum, item.Bunfob, item.Bunmuldan, item.Bunmulyan, item.Yangjcod,
                item.Bunwght, item.Bungunno
            ))

        debug(f\"[{methodNm}] List building completed - Bunduty: \" + str(len(bunduty_lst)) + 
              \", Bunitem: \" + str(len(bunitem_lst)))

        conn = None
        cursor = None
        
        try:
            trgtSystem = trgtSystem.split(\"_\")[3]
            objectNm = \"Database\"
            objectSeq = 0

            # Database 연결
            debug(f\"[{methodNm}] Attempting database connection...\")
            #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_ECIS, \"\"))
            #database = getJdbcConnStr(CONST_ECIS, \"\", piCode)
            #conn = cx_Oracle.connect(database)
            
            dbconn = py_custom.getJDBCThickMode(CONST_ECIS, None, piCode)

            debug(f\"[{methodNm}] JDBC String: \" + str(dbconn))
        
            libpath = getOracleThickLibPath()
    #        debug(libpath)
            cx_Oracle.init_oracle_client(lib_dir=libpath)
            conn = cx_Oracle.connect(
                user=dbconn[0],
                password=dbconn[1],
                dsn=dbconn[2]
            )
            
            
            debug(f\"[{methodNm}] Database connection SUCCESS\")
            
            cursor = conn.cursor()
            debug(f\"[{methodNm}] Cursor created\")

            # Bunduty 데이터 INSERT
            if bunduty_lst:
                debug(f\"[{methodNm}] Starting BUNDUTY insert...\")
                try:
                    cursor.prepare(SQL_EXIM002_BUNDUTY)
                    cursor.executemany(SQL_EXIM002_BUNDUTY, bunduty_lst)
                    bunduty_count = cursor.rowcount
                    succCnt += bunduty_count
                    debug(f\"[{methodNm}] BUNDUTY: \" + str(bunduty_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] BUNDUTY INSERT ERROR: \" + str(e)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # Bunitem 데이터 INSERT
            if bunitem_lst:
                debug(f\"[{methodNm}] Starting BUNITEM insert...\")
                try:
                    cursor.prepare(SQL_EXIM002_BUNITEM)
                    cursor.executemany(SQL_EXIM002_BUNITEM, bunitem_lst)
                    bunitem_count = cursor.rowcount
                    succCnt += bunitem_count
                    debug(f\"[{methodNm}] BUNITEM: \" + str(bunitem_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] BUNITEM INSERT ERROR: \" + str(e)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
            
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            debug(f\"[{methodNm}] Transaction committed successfully\")
            
            # 성공 메시지 구성
            #ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처리 (Bunduty:{printIntPrettyFormat(len(bunduty_lst))}, Bunitem: {printIntPrettyFormat(len(bunitem_lst))})\"
            #debug(f\"[{methodNm}] \" + ifData.resultMsg)

        except cx_Oracle.DatabaseError as e:
            piStat = \"E\"

            # 에러 메시지 구성
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] Database Error: \" + str(e)
            ifData.errorMsg = errMsg
            debug(errMsg)

            ifData.resultCode = piStat
            ifData.errorMsg = errMsg[:500]
            
            if conn is not None:
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
            errCnt = reqCnt
            
        except Exception as e:
            piStat = \"E\"

            # 에러 메시지 구성
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] System Exception: \" + str(e)
            ifData.errorMsg = errMsg
            debug(errMsg)

            ifData.resultCode = piStat
            ifData.errorMsg = \"System Error: \" + str(e)[:300]
            
            if conn is not None:
                try:
                    conn.rollback()
                except:
                    pass

        finally:
            if cursor is not None:
                cursor.close()
            if conn is not None:
                conn.close()
            procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")

    except Exception as e:
        piStat = \"E\"

        # 에러 메시지 구성
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] Outer Exception: \" + str(e)
        ifData.errorMsg = errMsg
        debug(errMsg)

        #ifRtn = setCreateResult()
        #ifRtn.piCode = piCode
        ifData.resultCode = piStat
        ifData.errorMsg = \"Outer Exception: \" + str(e)[:300]

    #ifData.resultCode = piStat if piStat is not None else \"S\"
    #rtn = saveIfLog(ifData)

    debug(f\"[{methodNm}] Creating response...\")
    result = py_comm._set_response(req, ifData, piDate, piTime)
    debug(f\"[{methodNm}] ===== END =====\")
    return result
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}