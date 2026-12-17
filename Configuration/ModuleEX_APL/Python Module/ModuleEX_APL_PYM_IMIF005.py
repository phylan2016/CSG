{
  "Key": "DR1762138254556",
  "Name": "PYM_IMIF005",
  "Type": "Python Module",
  "Version": 33,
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
from ultra.openapi.ModuleEX.OpenApiEX import ReqTradeExpmst_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procModuleIM_IF005_Python(wflNm, instanceNm, piCode, req):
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
    expmst_count = 0
    expsub_count = 0
    expsub_detail_count = 0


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
        expmst_items = getattr(d, 'Expmst', ReqTradeExpmst_D()).Items if hasattr(d, 'Expmst') else []
        expsub_items = getattr(d, 'Expsub', ReqTradeExpmst_D()).Items if hasattr(d, 'Expsub') else []
        expsub_detail_items = getattr(d, 'ExpsubDetail', ReqTradeExpmst_D()).Items if hasattr(d, 'ExpsubDetail') else []

        debug(f\"[{methodNm}] Data counts - Expmst: \" + str(len(expmst_items)) + 
              \", Expsub: \" + str(len(expsub_items)) + \", ExpsubDetail: \" + str(len(expsub_detail_items)))

        if not any([expmst_items, expsub_items, expsub_detail_items]):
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
        reqCnt = len(expmst_items) + len(expsub_items) + len(expsub_detail_items)

        expmst_lst = []
        expsub_lst = []
        expsub_detail_lst = []

        # Expmst 데이터 리스트 구성 (95개 컬럼)
        debug(f\"[{methodNm}] Building Expmst list...\")
        for item in expmst_items:
            expmst_lst.append((
                item.Deckey, item.Decbuho, item.Deckey1, item.Deckey2, item.Decchkd,
                item.Decsendgu, item.Decexsang, item.Decexgu, item.Decexcusn, item.Decexseq,
                item.Decgosang, item.Decgocusn, item.Decgoadd1, item.Decgoadd2, item.Decgozip,
                item.Decgoname, item.Decgosano, item.Decgoseq, item.Decmasang, item.Decmacusn,
                item.Decmasano, item.Decmaseq, item.Decmazip, item.Decindgp, item.Decbysang,
                item.Decbybuho, item.Decsinc1, item.Decsinc2, item.Decsinday, item.Decsingu,
                item.Decgumgu, item.Decgregu, item.Decgrejc, item.Deckjcod, item.Decindoc,
                item.Decisocod, item.Decisona, item.Decjukjeh, item.Decjhgu, item.Decussc,
                item.Decusyc, item.Decmaday, item.Decmulzip, item.Decmuladd, item.Decmulsn,
                item.Decinbwh, item.Decinno, item.Declcno, item.Decoldgu, item.Decwwc,
                item.Decdutygb, item.Decimsiyn, item.Decbansong, item.Deckpyn, item.Dectgn,
                item.Dectgc, item.Dectpon, item.Dectpoc, item.Deckjkc, item.Decusdhan,
                item.Dechwayul, item.Deckjkn, item.Dectskrw, item.Dectsusd, item.Decunimc,
                item.Decunimn, item.Decunim, item.Decinsuc, item.Decinsun, item.Decinsure,
                item.Deccontgb, item.Decmrnyn, item.Deccarno, item.Decucrno, item.Decusname,
                item.Decusday1, item.Decusday2, item.Declinec, item.Declinen, item.Decshipn,
                item.Decdepday, item.Decbwhcd, item.Deckrmk01, item.Deckrmk02, item.Deckrmk03,
                item.Deckrmk04, item.Deckrmk05, item.Deckrmk06, item.Deckrmk07, item.Deckrmk08,
                item.Deckrmk09, item.Deckrmk10, item.Decreqno, item.Dectransu, item.Decpasday
            ))

        # Expsub 데이터 리스트 구성 (26개 컬럼)
        debug(f\"[{methodNm}] Building Expsub list...\")
        for item in expsub_items:
            expsub_lst.append((
                item.Deckey, item.Decbuho, item.Deckey1, item.Deckey2, item.Declineno,
                item.Dechsno, item.Decguen1, item.Decguen2, item.Decmodel, item.Decsgn,
                item.Decsgc, item.Decskrw, item.Decspai, item.Decpon, item.Decpocod,
                item.Decsun, item.Decsuc, item.Decimpno, item.Decimpran, item.Decpcod,
                item.Decattyn, item.Decwsjno, item.Decwsjgg, item.Decwsjpo, item.Decwsjbg,
                item.Decftacd
            ))

        # ExpsubDetail 데이터 리스트 구성 (21개 컬럼)
        debug(f\"[{methodNm}] Building ExpsubDetail list...\")
        for item in expsub_detail_items:
            expsub_detail_lst.append((
                item.Deckey, item.Decbuho, item.Deckey1, item.Deckey2, item.Declineno,
                item.Decseq, item.Decgueke1, item.Decgueke2, item.Decgueke3, item.Decgueke4,
                item.Decgueke5, item.Decgueke6, item.Decgueke7, item.Decgueke8, item.Decsbun1,
                item.Decsbun2, item.Decsun, item.Decsuc, item.Decdanga, item.Decamount,
                item.Decjaecod
            ))

        debug(f\"[{methodNm}] List building completed - Expmst: \" + str(len(expmst_lst)) + 
              \", Expsub: \" + str(len(expsub_lst)) + \", ExpsubDetail: \" + str(len(expsub_detail_lst)))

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

            # Expmst 데이터 INSERT
            if expmst_lst:
                debug(f\"[{methodNm}] Starting EXPMST insert...\")
                try:
                    cursor.prepare(SQL_IM005_EXPMST)
                    cursor.executemany(SQL_IM005_EXPMST, expmst_lst)
                    expmst_count = cursor.rowcount
                    succCnt += expmst_count
                    debug(f\"[{methodNm}] EXPMST: \" + str(expmst_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] EXPMST INSERT ERROR: \" + str(e)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # Expsub 데이터 INSERT
            if expsub_lst:
                debug(f\"[{methodNm}] Starting EXPSUB insert...\")
                try:
                    cursor.prepare(SQL_IM005_EXPSUB)
                    cursor.executemany(SQL_IM005_EXPSUB, expsub_lst)
                    expsub_count = cursor.rowcount
                    succCnt += expsub_count
                    debug(f\"[{methodNm}] EXPSUB: \" + str(expsub_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] EXPSUB INSERT ERROR: \" + str(e)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # ExpsubDetail 데이터 INSERT
            if expsub_detail_lst:
                debug(f\"[{methodNm}] Starting EXPSUB_DETAIL insert...\")
                try:
                    cursor.prepare(SQL_IM005_EXPSUB_DETAIL)
                    cursor.executemany(SQL_IM005_EXPSUB_DETAIL, expsub_detail_lst)
                    expsub_detail_count = cursor.rowcount
                    succCnt += expsub_detail_count
                    debug(f\"[{methodNm}] EXPSUB_DETAIL: \" + str(expsub_detail_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] EXPSUB_DETAIL INSERT ERROR: \" + str(e)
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
            ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처 (Expmst: {printIntPrettyFormat(len(expmst_lst))}, Expsub: {printIntPrettyFormat(len(expsub_lst))}, ExpsubDetail: {printIntPrettyFormat(len(expsub_detail_lst))})\"
            debug(f\"[{methodNm}] \" + ifData.resultMsg)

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

    ifData.resultCode = piStat if piStat is not None else \"S\"
    rtn = saveIfLog(ifData)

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
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\b.zip"
}