{
  "Key": "DR1761870425999",
  "Name": "PYM_EXIF007",
  "Type": "Python Module",
  "Version": 29,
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
from ultra.openapi.ModuleEX.OpenApiEX import ReqTradeOanego_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procModuleEX_IF007_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(\"=\" * 80)
    debug(f\"[{methodNm}] ===== FUNCTION ENTRY =====\")
    debug(\"=\" * 80)
    debug(f\"[{methodNm}] Function called with:\")
    debug(f\"[{methodNm}]   wflNm: {wflNm}\")
    debug(f\"[{methodNm}]   instanceNm: {instanceNm}\")
    debug(f\"[{methodNm}]   piCode: {piCode}\")
    debug(f\"[{methodNm}]   req type: {type(req)}\")

    
    # 변수 초기화
    trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0
    objectNm = \"\"; objectSeq = 0; yyyyMM = \"\"

    ifData = createIFData(wflNm, instanceNm, piCode)

    # 각 테이블별 카운트 초기화
    oanego_count = 0
    oanego_doc_count = 0
    oanego_item_count = 0
    oanego_blinfo_count = 0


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
            debug(f\"[{methodNm}] {ifData.errorMsg}\")
            return py_comm._set_response(req, ifData, piDate, piTime)
            
        elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
            debug(f\"[{methodNm}] {ifData.errorMsg}\")
            return py_comm._set_response(req, ifData, piDate, piTime)

        d = req.openAPIUDR.d
        
        debug(f\"[{methodNm}] Extracting data from UDR...\")
        oanego_items = getattr(d, 'Oanego', ReqTradeOanego_D()).Items if hasattr(d, 'Oanego') else []
        oanego_doc_items = getattr(d, 'OanegoDoc', ReqTradeOanego_D()).Items if hasattr(d, 'OanegoDoc') else []
        oanego_item_items = getattr(d, 'OanegoItem', ReqTradeOanego_D()).Items if hasattr(d, 'OanegoItem') else []
        oanego_blinfo_items = getattr(d, 'OanegoBlinfo', ReqTradeOanego_D()).Items if hasattr(d, 'OanegoBlinfo') else []

        debug(f\"[{methodNm}] Data counts - Oanego: \" + str(len(oanego_items)) + 
              \", OanegoDoc: \" + str(len(oanego_doc_items)) +
              \", OanegoItem: \" + str(len(oanego_item_items)) +
              \", OanegoBlinfo: \" + str(len(oanego_blinfo_items)))

        if not any([oanego_items, oanego_doc_items, oanego_item_items, oanego_blinfo_items]):
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"No data found in any table.\"
            debug(f\"[{methodNm}] No valid data found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)

        # 대상 Database 선택
        debug(f\"[{methodNm}] Getting database info...\")
        #trgtSystem = getDbInfo(CONST_KNET, CONST_SH_PROD)
        trgtSystem = getDbProfile(CONST_KNET, CONST_SH, piCode)
            
        if not trgtSystem:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Database info not found from getDbInfo.\"
            debug(f\"[{methodNm}] {ifData.errorMsg}\")
            return py_comm._set_response(req, ifData, piDate, piTime)
        
        debug(f\"[{methodNm}] Target Database: \" + trgtSystem)

        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        reqCnt = (len(oanego_items) + len(oanego_doc_items) + 
                  len(oanego_item_items) + len(oanego_blinfo_items))

        oanego_lst = []
        oanego_doc_lst = []
        oanego_item_lst = []
        oanego_blinfo_lst = []

        # Oanego 데이터 리스트 구성
        debug(f\"[{methodNm}] Building Oanego list...\")
        for item in oanego_items:
            oanego_lst.append((
                item.Sn, item.Compid, item.Sendcode, item.Sendsubcode, item.Rcvcode, item.Rcvsubcode,
                item.Rcvname, item.Docnm, item.Doccd, item.Docidt, item.Docfnctcd, item.Docresptycd,
                item.Transactiontypecode, item.Transactionclasscode, item.Transactionclasstext,
                item.Importertypecode, item.Bankcode, item.Bankname, item.Bankbranchname,
                item.Bankcountrycode, item.Applicationdate, item.Plannedsettlementdate, item.Valuedate,
                item.Expiredate, item.Contractdate, item.Shippingdate, item.Contractnumber,
                item.Paymenttermscode, item.Paymenttermstext, item.Applicantidentifier,
                item.Applicantorgname1, item.Applicantorgname2, item.Applicantorgname3,
                item.Applicantaddresstext1, item.Applicantaddresstext2, item.Applicantaddresstext3,
                item.Signatureorgname, item.Signaturename, item.Signaturevaluetext, item.Importerorgname1,
                item.Importerorgname2, item.Importerorgname3, item.Importeraddresstext1,
                item.Importeraddresstext2, item.Importeraddresstext3, item.Importercountrycode,
                item.Forwarderorgname1, item.Forwarderorgname2, item.Forwarderorgname3,
                item.Insuranceorgname1, item.Insuranceorgname2, item.Insuranceorgname3,
                item.Contractamount, item.Contractamountcurrency, item.Negototalamount,
                item.Negototalamountcurrency, item.Fobtotalamount, item.Fobtotalamountcurrency,
                item.Banktransactiondescription1, item.Banktransactiondescription2,
                item.Banktransactiondescription3, item.Banktransactiondescription4,
                item.Banktransactiondescription5, item.Incotermscode, item.Incotermsdescriptiontext,
                item.Loadingcountrycode, item.Loadinglocationcode, item.Loadinglocationdescription,
                item.Destinationcountrycode, item.Destinationlocationcode,
                item.Destinationlocationdescription, item.Reshipmentcountrycode,
                item.Reshipmentlocationcode, item.Reshipmentlocationdescription,
                item.Deliverycountrycode, item.Deliverylocationdescription,
                item.Carriervehicleidentifier1, item.Carriervehicleidentifier2,
                item.Carriervehicletypecode1, item.Carriervehicletypecode2, item.Carriermrnidentifier1,
                item.Carriermrnidentifier2, item.Carriervehiclename1, item.Carriervehiclename2,
                item.Totaldocquantity, item.Contractdocquantity, item.Exportdeclarationdocquantity,
                item.Commercialinvoicedocquantity, item.Packinglistdocumentquantity,
                item.Bldocumentquantity, item.Awbdocumentquantity, item.Additionaldocument1,
                item.Additionaldocument2, item.Additionaldocument3, item.Additionaldocument4,
                item.Additionaldocument5, item.Ifseq, item.Ifflag, item.Erpstatus, item.Insertdate,
                item.Edistatus, item.Edidate, item.Eaistatus, item.Eaidate
            ))

        # OanegoDoc 데이터 리스트 구성
        debug(f\"[{methodNm}] Building OanegoDoc list...\")
        for item in oanego_doc_items:
            oanego_doc_lst.append((
                item.Sn, item.Docsn, item.Ifseq, item.Exportdeclarationidentifier,
                item.Commercialinvoiceidentifier, item.Exportdeclarationpresentdate,
                item.Commercialinvoicedate, item.Totalamount, item.Totalamountcurrency,
                item.Negoamount, item.Negoamountcurrency, item.Fobamount, item.Fobamountcurrency,
                item.Hscode, item.Itemname, item.Itemweight, item.Itemweightunit,
                item.Itemquantity, item.Itemquantityunit
            ))

        # OanegoItem 데이터 리스트 구성
        debug(f\"[{methodNm}] Building OanegoItem list...\")
        for item in oanego_item_items:
            oanego_item_lst.append((
                item.Sn, item.Docsn, item.Itemsn, item.Ifseq, item.Descriptiontext1,
                item.Descriptiontext2, item.Descriptiontext3, item.Descriptiontextcurr,
                item.Descriptiontext4, item.Descriptiontextunit, item.Descriptiontext5
            ))

        # OanegoBlinfo 데이터 리스트 구성
        debug(f\"[{methodNm}] Building OanegoBlinfo list...\")
        for item in oanego_blinfo_items:
            oanego_blinfo_lst.append((
                item.Sn, item.Docsn, item.Blinfosn, item.Ifseq, item.Blidentifier,
                item.Awbidentifier, item.Shippingdate
            ))

        debug(f\"[{methodNm}] List building completed - Oanego: \" + str(len(oanego_lst)) + 
              \", OanegoDoc: \" + str(len(oanego_doc_lst)) +
              \", OanegoItem: \" + str(len(oanego_item_lst)) + 
              \", OanegoBlinfo: \" + str(len(oanego_blinfo_lst)))

        conn = None
        cursor = None
        
        try:
            trgtSystem = trgtSystem.split(\"_\")[3]
            objectNm = \"Database\"
            objectSeq = 0

            # Database 연결
            debug(f\"[{methodNm}] Attempting database connection...\")
            #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_KNET, CONST_SH_PROD))
            #database = getJdbcConnStr(CONST_KNET, CONST_SH, piCode)
            #conn = cx_Oracle.connect(database)            

            dbconn = py_custom.getJDBCThickMode(CONST_KNET, CONST_SH, piCode)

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

            # Oanego 데이터 INSERT
            if oanego_lst:
                debug(f\"[{methodNm}] Starting OANEGO insert...\")
                try:
                    cursor.prepare(SQL_IF007_OANEGO)
                    cursor.executemany(SQL_IF007_OANEGO, oanego_lst)
                    oanego_count = cursor.rowcount
                    succCnt += oanego_count
                    debug(f\"[{methodNm}] OANEGO: \" + str(oanego_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] OANEGO INSERT ERROR: {str(e)}\"
                    saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # OanegoDoc 데이터 INSERT
            if oanego_doc_lst:
                debug(f\"[{methodNm}] Starting OANEGO_DOC insert...\")
                try:
                    cursor.prepare(SQL_IF007_OANEGO_DOC)
                    cursor.executemany(SQL_IF007_OANEGO_DOC, oanego_doc_lst)
                    oanego_doc_count = cursor.rowcount
                    succCnt += oanego_doc_count
                    debug(f\"[{methodNm}] OANEGO_DOC: \" + str(oanego_doc_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] OANEGO_DOC INSERT ERROR: {str(e)}\"
                    saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # OanegoItem 데이터 INSERT
            if oanego_item_lst:
                debug(f\"[{methodNm}] Starting OANEGO_ITEM insert...\")
                try:
                    cursor.prepare(SQL_IF007_OANEGO_ITEM)
                    cursor.executemany(SQL_IF007_OANEGO_ITEM, oanego_item_lst)
                    oanego_item_count = cursor.rowcount
                    succCnt += oanego_item_count
                    debug(f\"[{methodNm}] OANEGO_ITEM: \" + str(oanego_item_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] OANEGO_ITEM INSERT ERROR: {str(e)}\"
                    saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)
                    #ifData.resultCode = piStat
                    #ifData.errorMsg = errMsg
                    #rtn = saveIfLog(ifData)
                    debug(errMsg)
                    raise

            # OanegoBlinfo 데이터 INSERT
            if oanego_blinfo_lst:
                debug(f\"[{methodNm}] Starting OANEGO_BLINFO insert...\")
                try:
                    cursor.prepare(SQL_IF007_OANEGO_BLINFO)
                    cursor.executemany(SQL_IF007_OANEGO_BLINFO, oanego_blinfo_lst)
                    oanego_blinfo_count = cursor.rowcount
                    succCnt += oanego_blinfo_count
                    debug(f\"[{methodNm}] OANEGO_BLINFO: \" + str(oanego_blinfo_count) + \" records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] OANEGO_BLINFO INSERT ERROR: {str(e)}\"
                    saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)
                    debug(errMsg)
                    raise

            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
            
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            debug(f\"[{methodNm}] Transaction committed successfully\")
            
            # 성공 메시지 구성
            #ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처리 (Oanego: {printIntPrettyFormat(len(oanego_lst)), OanegoDoc: {printIntPrettyFormat(len(oanego_doc_lst))}, OanegoItem: {printIntPrettyFormat(len(oanego_item_lst)), OanegoBlinfo: {printIntPrettyFormat(len(oanego_blinfo_lst))})\"
            #debug(f\"[{methodNm}] {ifData.resultMsg}\")

        except cx_Oracle.DatabaseError as e:
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] Error message: {str(e)}\"
            ifData.errorMsg = errMsg
            # 에러 메시지 구성
            debug(errMsg)
            
            if conn is not None:
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
            
            if conn is not None:
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
            
        except Exception as e:
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] System Exception: {str(e)}\"
            ifData.errorMsg = errMsg
            debug(errMsg)
            
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
            
            if conn is not None:
                try:
                    debug(f\"[{methodNm}] Rolling back transaction...\")
                    conn.rollback()
                    debug(f\"[{methodNm}] Transaction rolled back\")
                except:
                    pass

        finally:
            if cursor is not None:
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn is not None:
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")
            debug(f\"[{methodNm}] Database resources cleaned up\")

    except Exception as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] Outer Exception: {str(e)}\"
        ifData.errorMsg = errMsg
        debug(errMsg)

        #debug(f\"[{methodNm}] Outer Traceback: \" + traceback.format_exc())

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