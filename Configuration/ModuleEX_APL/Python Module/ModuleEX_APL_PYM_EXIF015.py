{
  "Key": "DR1764918108956",
  "Name": "PYM_EXIF015",
  "Type": "Python Module",
  "Version": 34,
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
import inspect
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleEX_APL.APL_SQL_Functions import *
from ultra.openapi.ModuleEX.OpenApiEX import ReqCustomsDeclRecv_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procModuleEX_IF015_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(f\"[{methodNm}] start......\")
    
    # 변수 초기화
    trgtDB = \"\"
    startDttm = \"\"
    piDate = \"\"
    piTime = \"\"
    piStat = \"S\"
    errCode = \"\"
    errMsg = \"\"

    ifData = createIFData(wflNm, instanceNm, piCode)

    # 각 테이블별 카운트 초기화
    expmst_count = 0
    expmst_cont_count = 0
    expsub_count = 0
    expsub_detail_count = 0
    expsub_dtl_chm_count = 0
    
    
    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    piDate = startDttm[:8]  # YYYYMMDD (8자리)
    piTime = time.strftime(\"%H%M%S\")  # HHMMSS (6자리)
    
    # 요청 데이터 검증
    debug(\"openAPIUDR ==> \" + str(req.openAPIUDR) + \", path: \" + req.path)
    if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] No OpenAPIUDR found.\"
        debug(errMsg)

        ifData.resultCode = piStat
        ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile for /DR/EX/CustomsDeclRecv.\"
        return py_comm._set_response_with_data(req, ifData, piDate, piTime, None)
        
    elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Invalid OpenAPIUDR data.\"
        debug(errMsg)

        ifData.resultCode = piStat
        ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
        return py_comm._set_response_with_data(req, ifData, piDate, piTime, None)
    
    d = req.openAPIUDR.d
    
    # Decreqno 추출
    if not hasattr(d, 'Decreqno') or not d.Decreqno:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Decreqno not found.\"
        debug(errMsg)

        ifData.resultCode = piStat
        ifData.errorMsg = \"Decreqno is required.\"
        return py_comm._set_response_with_data(req, ifData, piDate, piTime, None)
    
    decreqno = d.Decreqno.strip()
    debug(f\"[{methodNm}] Decreqno: \" + decreqno)
    
    # 대상 Database 선택
    #trgtSystem = getDbInfo(CONST_KNET, CONST_SH_PROD)
    #trgtSystem = getDbProfile(CONST_KNET, CONST_SH, piCode)
    trgtSystem = getDbProfile(CONST_ECIS, None, piCode)
    debug(f\"[{methodNm}] Retrieved trgtSystem: \" + str(trgtSystem))
    if not trgtSystem:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Database info({trgtSystem}) not found.\"
        debug(errMsg)

        ifData.resultCode = piStat
        ifData.errorMsg = \"Database info not found from getDbInfo.\"
        return py_comm._set_response_with_data(req, ifData, piDate, piTime, None)

    debug(f\"[{methodNm}] 대상 Database : \" + trgtSystem)
    
    conn = None
    cursor = None
    result_data = None
    
    try:
        #trgtSystem = trgtSystem.split(\"_\")[3]
        
        # Database 연결
        #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_KNET, CONST_SH_PROD))
        #database = getJdbcConnStr(CONST_ECIS, None, piCode)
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
        
                        
        cursor = conn.cursor()
        debug(f\"[{methodNm}] \" + trgtSystem + \" Database connected...\")
        
        # 1. RST_EXPMST 조회
        rst_expmst_list = query_rst_expmst(cursor, decreqno)
        expmst_count = len(rst_expmst_list)
        debug(f\"[{methodNm}] RST_EXPMST: \" + str(expmst_count) + \" records\")
        
        # 2. RST_EXPMST_CONT 조회
        rst_expmst_cont_list = query_rst_expmst_cont(cursor, decreqno)
        expmst_cont_count = len(rst_expmst_cont_list)
        debug(f\"[{methodNm}] RST_EXPMST_CONT: \" + str(expmst_cont_count) + \" records\")
        
        # 3. RST_EXPSUB 조회
        rst_expsub_list = query_rst_expsub(cursor, decreqno)
        expsub_count = len(rst_expsub_list)
        debug(f\"[{methodNm}] RST_EXPSUB: \" + str(expsub_count) + \" records\")
        
        # 4. RST_EXPSUB_DETAIL 조회
        rst_expsub_detail_list = query_rst_expsub_detail(cursor, decreqno)
        expsub_detail_count = len(rst_expsub_detail_list)
        debug(f\"[{methodNm}] RST_EXPSUB_DETAIL: \" + str(expsub_detail_count) + \" records\")
        
        # 5. RST_EXPSUB_DTL_CHM 조회
        rst_expsub_dtl_chm_list = query_rst_expsub_dtl_chm(cursor, decreqno)
        expsub_dtl_chm_count = len(rst_expsub_dtl_chm_list)
        debug(f\"[{methodNm}] RST_EXPSUB_DTL_CHM: \" + str(expsub_dtl_chm_count) + \" records\")
        
        # 결과 데이터 구성
        result_data = {
            \"RSTEXPMST\": {\"results\": rst_expmst_list},
            \"RSTEXPMSTCONT\": {\"results\": rst_expmst_cont_list},
            \"RSTEXPSUB\": {\"results\": rst_expsub_list},
            \"RSTEXPSUBDETAIL\": {\"results\": rst_expsub_detail_list},
            \"RSTEXPSUBDTLCHM\": {\"results\": rst_expsub_dtl_chm_list}
        }
        
        # 성공 메시지
        total_count = expmst_count + expmst_cont_count + expsub_count + expsub_detail_count + expsub_dtl_chm_count
        ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(total_count)} 건 처리\"
        debug(f\"[{methodNm}] \" + ifData.resultMsg)
        
    except cx_Oracle.DatabaseError as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        
        # 에러 메시지 구성
        errMsg = f\"[{methodNm}] Database Error: \" + str(e)
        debug(errMsg)
        
        if hasattr(e.args[0], 'code'):
            errCode = e.args[0].code
            ifData.errorMsg = \"Database Error [\" + str(errCode) + \"]: \" + errMsg[:200]
        else:
            ifData.errorMsg = \"Database Error: \" + errMsg[:300]
            
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Exception: \" + str(e)
        debug(errMsg)
        
        ifData.resultCode = piStat
        ifData.errorMsg = \"System Error: \" + str(e)[:300]
        
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

    return py_comm._set_response_with_data(req, ifData, piDate, piTime, result_data)


def query_rst_expmst(cursor, decreqno):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"RST_EXPMST 조회\"\"\"
    sql = SQL_EXIF015_RST_EXPMST
    cursor.execute(sql, [decreqno])
    columns = [col[0] for col in cursor.description]
    results = []
    
    for row in cursor:
        item = {}
        for idx, col_name in enumerate(columns):
            # 컬럼명 변환: DEC_REQ_NO → Decreqno
            col_name_lower = col_name.lower().replace('_', '')
            col_name_camel = col_name_lower[0].upper() + col_name_lower[1:]
            
            value = row[idx]
            item[col_name_camel] = convert_value(value)
        
        results.append(item)
    
    return results


def query_rst_expmst_cont(cursor, decreqno):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"RST_EXPMST_CONT 조회\"\"\"
    sql = SQL_EXIF015_RST_EXPMST_CONT
    cursor.execute(sql, [decreqno])
    columns = [col[0] for col in cursor.description]
    results = []
    
    for row in cursor:
        item = {}
        for idx, col_name in enumerate(columns):
            col_name_lower = col_name.lower().replace('_', '')
            col_name_camel = col_name_lower[0].upper() + col_name_lower[1:]
            
            value = row[idx]
            item[col_name_camel] = convert_value(value)
        
        results.append(item)
    
    return results


def query_rst_expsub(cursor, decreqno):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"RST_EXPSUB 조회\"\"\"
    sql = SQL_EXIF015_RST_EXPSUB
    cursor.execute(sql, [decreqno])
    columns = [col[0] for col in cursor.description]
    results = []
    
    for row in cursor:
        item = {}
        for idx, col_name in enumerate(columns):
            col_name_lower = col_name.lower().replace('_', '')
            col_name_camel = col_name_lower[0].upper() + col_name_lower[1:]
            
            value = row[idx]
            item[col_name_camel] = convert_value(value)
        
        results.append(item)
    
    return results


def query_rst_expsub_detail(cursor, decreqno):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"RST_EXPSUB_DETAIL 조회\"\"\"
    sql = SQL_EXIF015_RST_EXPSUB_DETAIL
    cursor.execute(sql, [decreqno])
    columns = [col[0] for col in cursor.description]
    results = []
    
    for row in cursor:
        item = {}
        for idx, col_name in enumerate(columns):
            col_name_lower = col_name.lower().replace('_', '')
            col_name_camel = col_name_lower[0].upper() + col_name_lower[1:]
            
            value = row[idx]
            item[col_name_camel] = convert_value(value)
        
        results.append(item)
    
    return results


def query_rst_expsub_dtl_chm(cursor, decreqno):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"RST_EXPSUB_DTL_CHM 조회\"\"\"
    sql = SQL_EXIF015_RST_EXPSUB_DTL_CHM
    cursor.execute(sql, [decreqno])
    columns = [col[0] for col in cursor.description]
    results = []
    
    for row in cursor:
        item = {}
        for idx, col_name in enumerate(columns):
            col_name_lower = col_name.lower().replace('_', '')
            col_name_camel = col_name_lower[0].upper() + col_name_lower[1:]
            
            value = row[idx]
            item[col_name_camel] = convert_value(value)
        
        results.append(item)
    
    return results


def convert_value(value):
    methodNm = inspect.currentframe().f_code.co_name
    \"\"\"값 변환 (DATE, NUMBER, STRING)\"\"\"
    if value is None:
        return \"\"
    elif hasattr(value, 'strftime'):  # DATE 타입
        return value.strftime('%Y%m%d')
    elif isinstance(value, (int, float)):  # NUMBER 타입
        return str(value)
    else:  # STRING 타입
        return str(value).strip() if value else \"\"

",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\b.zip"
}