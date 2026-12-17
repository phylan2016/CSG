{
  "Key": "DR1775091466357",
  "Name": "PYM_CO_I_040",
  "Type": "Python Module",
  "Version": 26,
  "Folder": "ModuleCO_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "
import oracledb as cx_Oracle
import time
import inspect
import json
#import traceback
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleCO_APL.APL_SQL_Functions import *
#from apl.ModuleCO_APL.APL_SetRespCO import *
from ultra.openapi.ModuleCO.OpenApiCO import ReqCostcenterDept_D;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *
from datetime import datetime

# ==================== COIF040 코스트센터 부서 매핑 ====================
def processCO_I_040(wflNm, instanceNm, piCode, rcUDR):
    methodNm = inspect.currentframe().f_code.co_name

    
    # 1. 초기화 및 시간 설정
    reqCnt = 0
    now = datetime.now()
    piDate = now.strftime('%Y%m%d')
    piTime = now.strftime('%H%M%S')
    piStat = \"S\" 
    conn, cursor = None, None

    totalRows_ins = 0
    errMsg = None

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    ifData = createIFData(wflNm, instanceNm, piCode)

    # 요청 데이터 검증
    try:
        if not hasattr(rcUDR, 'openAPIUDR') or rcUDR.openAPIUDR is None:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.resultCode = piStat
            ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile.\"
            errMsg = f\"[{methodNm}] No OpenAPIUDR found.\"
            debug(errMsg)
            return py_comm._set_response(rcUDR, ifData, piDate, piTime)
                
        elif not hasattr(rcUDR.openAPIUDR, 'd') or rcUDR.openAPIUDR.d is None:  
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
            errMsg = f\"[{methodNm}] Invalid OpenAPIUDR data.\"
            debug(errMsg)
            return py_comm._set_response(rcUDR, ifData, piDate, piTime)    
        
        d = rcUDR.openAPIUDR.d
        data_items = getattr(d, 'CostcenterDept', ReqCostcenterDept_D()).items if hasattr(d, 'CostcenterDept') else []
        reqCnt = len(data_items)
        debug(f\"[{methodNm}] Data Counts - items : \" + str(reqCnt))
        
        if not data_items:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"No data found in any table.\"
            errMsg = f\"[{methodNm}] No valid data found.\"
            debug(errMsg)
            return py_comm._set_response(rcUDR, ifData, piDate, piTime)   

        # item 데이터 리스트 구성
        data_rows = []
        for item in data_items:
            data_rows.append((
                    item.Zifcd, item.Diekz, item.Bukrs, item.Deptno, item.Kostl, 
                    item.Ltxko, item.Datab, item.Ernamcm, item.Erdatgl, item.Aenamcm, 
                    item.Aedatgl, item.Zimecsnflg, item.Plant, item.Arbpl, item.Arbplnm, 
                    item.Auslt, piCode, piStat, piDate, piTime
                  ))
            
        # 요청 Data 중 첫번째 Data에서 플랜트코드(Bukrs 가져오기)
        bukrs = data_items[0].Bukrs

        # 4. JDBC 파싱 및 연결 (정규식 및 그룹 이름 활용)
        debug(f\"[{methodNm}] Getting JDBC connection string...\")
#        jdbc_string = getJdbcConnectionString(CONST_HUBIC, bukrs)
#        debug(f\"[{methodNm}] JDBC String: \" + str(jdbc_string))
        
        # DB connection
        debug(f\"[{methodNm}] Connecting to HUBIC DB...\")        
#        conn = cx_Oracle.connect(jdbc_string)
        #dbconn = py_comm.getJDBCThickMode(CONST_HUBIC, bukrs)
        dbconn = py_custom.getJDBCThickMode(CONST_HUBIC, bukrs, piCode)

        debug(f\"[{methodNm}] JDBC String: \" + str(dbconn))
        
        libpath = getOracleThickLibPath()
#        debug(libpath)
        cx_Oracle.init_oracle_client(lib_dir=libpath)
        conn = cx_Oracle.connect(
            user=dbconn[0],
            password=dbconn[1],
            dsn=dbconn[2]
        )
        cursor = conn.cursor()
        debug(f\"[{methodNm}] DB Connection SUCCESS\")
        
        # 7. Bulk Insert
        debug(f\"[{methodNm}] Insert 실행\")
        cursor.executemany(SQL_COIF040, data_rows)
        totalRows_ins = totalRows_ins + cursor.rowcount
        debug(f\"[{methodNm}] inserted: \" + str(cursor.rowcount) + \" rows\")
        conn.commit()
        debug(f\"[{methodNm}] Commit 완료\")
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows_ins)} 건 처리\"

    except Exception as e: 
        piStat = \"E\"
        errMsg = \"에러 발생 !!!! 에러 메세지 : \" + str(e)
        ifData.resultMsg = \"Error: \" + errMsg[:500]
        debug(errMsg)
        if conn: conn.rollback()
        debug(f\"[{methodNm}] Critical Error: {str(e)}\")
        #debug(traceback.format_exc())
        
    finally: 
        if cursor:
            debug(f\"[{methodNm}] Closing cursor...\")
            cursor.close()
        if conn: 
            debug(f\"[{methodNm}] Closing connection...\")
            conn.close()
        debug(f\"[{methodNm}] Database resources cleaned up\")

    # 9. 최종 로그 저장 및 반환
    debug(f\"[{methodNm}] INSERT 건수: {totalRows_ins}\")
    
    ifData.resultCode = piStat
    ifData.resData = rcUDR.body.decode('utf-8')
    #rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Ins: {totalRows_ins}\")
        
    return py_comm._set_response(rcUDR, ifData, piDate, piTime)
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