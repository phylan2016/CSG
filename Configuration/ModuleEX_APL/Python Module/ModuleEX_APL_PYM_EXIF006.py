{
  "Key": "DR1761809243278",
  "Name": "PYM_EXIF006",
  "Type": "Python Module",
  "Version": 27,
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
from ultra.openapi.ModuleEX.OpenApiEX import ReqTradeAppPcr_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procModuleEX_IF006_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(f\"[{methodNm}] start......\")
    # 변수 초기화
    trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0
    objectNm = \"\"; objectSeq = 0; yyyyMM = \"\"

    ifData = createIFData(wflNm, instanceNm, piCode)

    # 각 테이블별 카운트 초기화
    master_count = 0
    litem_detail_count = 0
    litem_ftx_detail_count = 0
    basdoc_detail_count = 0
    basdoc_ftx_detail_count = 0

    # 기본 응답 설정
    #ifRtn = setCreateResult(piCode)

    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    yyyyMM = startDttm[:6]
    piDate = startDttm[:8]  # YYYYMMDD (8자리)
    piTime = time.strftime(\"%H%M%S\") + \"00\"  # HHMMSS00 (8자리)

    # 요청 데이터 검증
    if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile for /DR/EX/TradeAppPcr.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)
        
    elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    debug(\"openAPIUDR ==> \" + str(req.openAPIUDR) + \", path: \" + req.path)

    d = req.openAPIUDR.d
    apppcr_master_items = getattr(d, 'ApppcrMaster', ReqTradeAppPcr_D()).Items if hasattr(d, 'ApppcrMaster') else []
    apppcr_litem_detail_items = getattr(d, 'ApppcrLitemDetail', ReqTradeAppPcr_D()).Items if hasattr(d, 'ApppcrLitemDetail') else []
    apppcr_litem_ftx_detail_items = getattr(d, 'ApppcrLitemFtxDetail', ReqTradeAppPcr_D()).Items if hasattr(d, 'ApppcrLitemFtxDetail') else []
    apppcr_basdoc_detail_items = getattr(d, 'ApppcrBasdocDetail', ReqTradeAppPcr_D()).Items if hasattr(d, 'ApppcrBasdocDetail') else []
    apppcr_basdoc_ftx_detail_items = getattr(d, 'ApppcrBasdocFtxDetail', ReqTradeAppPcr_D()).Items if hasattr(d, 'ApppcrBasdocFtxDetail') else []

    if not any([apppcr_master_items, apppcr_litem_detail_items, apppcr_litem_ftx_detail_items, 
                apppcr_basdoc_detail_items, apppcr_basdoc_ftx_detail_items]):
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"No data found in ApppcrMaster, ApppcrLitemDetail, ApppcrLitemFtxDetail, ApppcrBasdocDetail, or ApppcrBasdocFtxDetail.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    # 대상 Database 선택 (고정 CONST_HQ 사용)
    #trgtSystem = getDbInfo(CONST_KNET, CONST_SH_PROD)
    trgtSystem = getDbProfile(CONST_KNET, CONST_SH, piCode)
    debug(f\"[{methodNm}] Retrieved trgtSystem: \" + str(trgtSystem))
    if not trgtSystem:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"Database info not found from getDbInfo : {trgtSystem}.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    debug(f\"[{methodNm}] 대상 Database : \" + trgtSystem)

    dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
    reqCnt = (len(apppcr_master_items) + len(apppcr_litem_detail_items) + 
              len(apppcr_litem_ftx_detail_items) + len(apppcr_basdoc_detail_items) + 
              len(apppcr_basdoc_ftx_detail_items))

    master_lst = []
    litem_detail_lst = []
    litem_ftx_detail_lst = []
    basdoc_detail_lst = []
    basdoc_ftx_detail_lst = []

    # Master 데이터 리스트 구성
    for item in apppcr_master_items:
        master_lst.append((
            item.Ifseq, item.Sn, item.Compid, item.Sendcode, item.Sendsubcode, item.Rcvcode, item.Rcvsubcode,
            item.Rcvname, item.Docnm, item.Doccd, item.Bfomodifypurordidt, item.Docidt, item.Docfnctcd,
            item.Docresptycd, item.Refdoctycd, item.Refdocidt, item.Isscd, item.Applptorgnm,
            item.Applptorgceonm, item.Applptorgidt, item.Applptaddrln1txt, item.Applptaddrln2txt,
            item.Applptaddrln3txt, item.Splrptorgcd, item.Splrptorgnm, item.Splrptorgceonm,
            item.Splrptorgidt, item.Splrptaddrln1txt, item.Splrptaddrln2txt, item.Splrptaddrln3txt,
            item.Matdomorfontypecd, item.Matdomorfondsc, item.Smytotqty, item.Smytotqtyunit,
            item.Smytotamt, item.Smytotamtcurr, item.Smytotfonamt, item.Smytotfonamtcurr,
            item.Smyallowcharind, item.Smyallowcharamt1, item.Smyallowcharamtcurr1,
            item.Smyallowcharamt2, item.Smyallowcharamtcurr2, item.Smysignptorgnm,
            item.Smysignptorgceonm, item.Smysignptvaltxt, item.Smyconfbkorgcompid,
            item.Smyconfbkorgidt, item.Smyconfbkorgnm, item.Smyconfbkbranorgnm,
            item.Smyissbkorgcompid, item.Smyissbkorgidt, item.Smyissbkorgnm,
            item.Smyissbkbranorgnm, item.Itmpurcdt, item.Imexcd, item.Pcrlicsn,
            item.Status, item.Useyn, item.Insdt, item.Insid, item.Uptdt, item.Uptid,
            item.Splrptmailidt, item.Splrptmaildmn, item.Ifflag, item.Erpstatus,
            item.Insertdate, item.Edistatus, item.Edidate, item.Eaistatus, item.Eaidate
        ))

    # LitemDetail 데이터 리스트 구성
    for item in apppcr_litem_detail_items:
        litem_detail_lst.append((
            item.Ifseq,                     # :1  IF_SEQ
            item.Sn,                        # :2  SN
            item.Itmsn,                     # :3  ITMSN
            item.Itmcd,                     # :4  ITMCD
            item.Hscd,                      # :5  HSCD
            item.Itmnm1,                    # :6  ITMNM1
            item.Itmnm2,                    # :7  ITMNM2
            item.Itmnm3,                    # :8  ITMNM3
            item.Itmnm4,                    # :9  ITMNM4
            item.Itmnm5,                    # :10 ITMNM5
            item.Itmftx1,                   # :11 ITMFTX1
            item.Itmftx2,                   # :12 ITMFTX2
            item.Itmftx3,                   # :13 ITMFTX3
            item.Itmftx4,                   # :14 ITMFTX4
            item.Itmftx5,                   # :15 ITMFTX5
            item.Lnitmntdesctxt1,           # :16 LNITMNTDESCTXT1
            item.Lnitmntdesctxt2,           # :17 LNITMNTDESCTXT2
            item.Lnitmntdesctxt3,           # :18 LNITMNTDESCTXT3
            item.Lnitmntdesctxt4,           # :19 LNITMNTDESCTXT4
            item.Lnitmntdesctxt5,           # :20 LNITMNTDESCTXT5
            item.Untprcamt,                 # :21 UNTPRCAMT
            item.Lnitmbsprcbsqty,           # :22 LNITMBSPRCBSQTY
            item.Lnitmbsprcbsqtyunit,       # :23 LNITMBSPRCBSQTYUNIT
            item.Qty,                       # :24 QTY
            item.Qtyunit,                   # :25 QTYUNIT
            item.Amt,                       # :26 AMT
            item.Amtcurr,                   # :27 AMTCURR
            item.Itmpurcdt,                 # :28 ITMPURCDT
            item.Lnitmfrgamtcurr,           # :29 LNITMFRGAMTCURR
            item.Lnitmfrgamt,               # :30 LNITMFRGAMT
            item.Lnitmfrgbsamtcurr,         # :31 LNITMFRGBSAMTCURR
            item.Lnitmfrgbsamt,             # :32 LNITMFRGBSAMT
            item.Lnitmallcharindi,          # :33 LNITMALLCHARINDI
            item.Lnitmallcharamtcurr,       # :34 LNITMALLCHARAMTCURR
            item.Lnitmallcharamt,           # :35 LNITMALLCHARAMT
            item.Lnitmallcharusdamtcurr,    # :36 LNITMALLCHARUSDAMTCURR ← 추가!
            item.Lnitmallcharusdamt,        # :37 LNITMALLCHARUSDAMT ← 추가!
            item.Pkgqty,                    # :38 PKGQTY
            item.Pkgqtyunit,                # :39 PKGQTYUNIT
            item.Netwgt,                    # :40 NETWGT
            item.Netwgtunit,                # :41 NETWGTUNIT
            item.Totwg,                     # :42 TOTWG
            item.Totwgunit,                 # :43 TOTWGUNIT
            item.Mesmt,                     # :44 MESMT
            item.Mesmtunit                  # :45 MESMTUNIT
        ))

    # LitemFtxDetail 데이터 리스트 구성
    for item in apppcr_litem_ftx_detail_items:
        litem_ftx_detail_lst.append((
            item.Ifseq, item.Sn, item.Itmsn, item.Ftxsn, item.Varientcode, item.Varientid,
            item.Fdesc, item.Desclen
        ))

    # BasdocDetail 데이터 리스트 구성
    for item in apppcr_basdoc_detail_items:
        basdoc_detail_lst.append((
            item.Ifseq, item.Sn, item.Basdocsn, item.Smyrefinfodoccd, item.Smyrefinfodocidt,
            item.Smyrefinfoclasidhsidt, item.Itmcd, item.Smyrefinfoitmnm1, item.Smyrefinfoitmnm2,
            item.Smyrefinfoitmnm3, item.Smyrefinfoitmnm4, item.Smyrefinfoitmnm5,
            item.Smyrefinfolettofcredamtcurr, item.Smyrefinfolettofcredamt,
            item.Smyrefinfolettofcredeffdt, item.Smyrefinfoshpmshipdt, item.Newmodyn,
            item.Isuenum, item.Basdocremamtcurr, item.Basdocremamt, item.Basdocuseamtcurr,
            item.Basdocuseamt, item.Confbkidt, item.Confbknm, item.Confbkbrannm,
            item.Apprdosn, item.Ntncd, item.Taxqty
        ))

    # BasdocFtxDetail 데이터 리스트 구성
    for item in apppcr_basdoc_ftx_detail_items:
        basdoc_ftx_detail_lst.append((
            item.Ifseq, item.Sn, item.Basdocsn, item.Ftxsn, item.Varientcode, item.Varientid,
            item.Fdesc, item.Desclen
        ))

    debug(f\"[{methodNm}] Master: \" + str(len(master_lst)) + 
          \", LitemDetail: \" + str(len(litem_detail_lst)) +
          \", LitemFtxDetail: \" + str(len(litem_ftx_detail_lst)) + 
          \", BasdocDetail: \" + str(len(basdoc_detail_lst)) +
          \", BasdocFtxDetail: \" + str(len(basdoc_ftx_detail_lst)))

    conn = None
    cursor = None
    try:
        trgtSystem = trgtSystem.split(\"_\")[3]
        objectNm = \"Database\"
        objectSeq = 0

        # Database 연결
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


        cursor = conn.cursor()
        debug(f\"[{methodNm}] \" + trgtSystem + \" Database connected...\")

        # Master 데이터 INSERT
        if master_lst:
            cursor.prepare(SQL_IF006_APPPCR_MASTER)
            cursor.executemany(SQL_IF006_APPPCR_MASTER, master_lst)
            master_count = cursor.rowcount
            succCnt += master_count
            debug(f\"[{methodNm}] APPPCR_MASTER: \" + str(master_count) + \" records inserted\")

        # LitemDetail 데이터 INSERT
        if litem_detail_lst:
            cursor.prepare(SQL_IF006_APPPCRLITEM_DETAIL)
            cursor.executemany(SQL_IF006_APPPCRLITEM_DETAIL, litem_detail_lst)
            litem_detail_count = cursor.rowcount
            succCnt += litem_detail_count
            debug(f\"[{methodNm}] APPPCRLITEM_DETAIL: \" + str(litem_detail_count) + \" records inserted\")

        # LitemFtxDetail 데이터 INSERT
        if litem_ftx_detail_lst:
            cursor.prepare(SQL_IF006_APPPCRLITEM_FTX_DETAIL)
            cursor.executemany(SQL_IF006_APPPCRLITEM_FTX_DETAIL, litem_ftx_detail_lst)
            litem_ftx_detail_count = cursor.rowcount
            succCnt += litem_ftx_detail_count
            debug(f\"[{methodNm}] APPPCRLITEM_FTX_DETAIL: \" + str(litem_ftx_detail_count) + \" records inserted\")

        # BasdocDetail 데이터 INSERT
        if basdoc_detail_lst:
            cursor.prepare(SQL_IF006_APPPCRBASDOC_DETAIL)
            cursor.executemany(SQL_IF006_APPPCRBASDOC_DETAIL, basdoc_detail_lst)
            basdoc_detail_count = cursor.rowcount
            succCnt += basdoc_detail_count
            debug(f\"[{methodNm}] APPPCRBASDOC_DETAIL: \" + str(basdoc_detail_count) + \" records inserted\")

        # BasdocFtxDetail 데이터 INSERT
        if basdoc_ftx_detail_lst:
            cursor.prepare(SQL_IF006_APPPCRBASDOC_FTX_DETAIL)
            cursor.executemany(SQL_IF006_APPPCRBASDOC_FTX_DETAIL, basdoc_ftx_detail_lst)
            basdoc_ftx_detail_count = cursor.rowcount
            succCnt += basdoc_ftx_detail_count
            debug(f\"[{methodNm}] APPPCRBASDOC_FTX_DETAIL: \" + str(basdoc_ftx_detail_count) + \" records inserted\")

        dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
        conn.commit()
        
        # 성공 메시지 구성
        #ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처리 (Master: {printIntPrettyFormat(len(master_lst))} , LitemDetail: {printIntPrettyFormat(len(litem_detail_lst))}, LitemFtxDetail: {printIntPrettyFormat(len(litem_ftx_detail_lst))} , BasdocDetail: {printIntPrettyFormat(len(basdoc_detail_lst))}, BasdocFtxDetail: {printIntPrettyFormat(len(basdoc_ftx_detail_lst))})\"
        #debug(f\"[{methodNm}] {ifData.resultMsg}\")

    except cx_Oracle.DatabaseError as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] Database Error: \" + str(e)
        ifData.errorMsg = errMsg

        # 에러 메시지 구성
        if hasattr(e.args[0], 'code'):
            errCode = e.args[0].code
            if errCode == 1:
                ifData.errorMsg = \"Unique constraint violation: Duplicate data found\"
            elif errCode == 1400:
                ifData.errorMsg = \"Cannot insert NULL: Required field missing\"
            elif errCode == 1722:
                ifData.errorMsg = \"Invalid number: Check numeric field values\"
            elif errCode == 12899:
                ifData.errorMsg = \"Value too large: Field value exceeds maximum length\"
            else:
                ifData.errorMsg = \"Database Error [\" + str(errCode) + \"]: \" + errMsg[:200]
        else:
            ifData.errorMsg = \"Database Error: \" + errMsg[:300]
            
        debug(errMsg)

        if conn is not None:
            conn.rollback()
            debug(f\"[{methodNm}] Transaction rolled back\")
        errCnt = reqCnt
        
    except Exception as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] Exception: \" + str(e)
        ifData.errorMsg = errMsg
        debug(errMsg)
        
        if conn is not None:
            try:
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            except:
                pass

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()
        procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")

    #ifData.resultCode = piStat
    #rtn = saveIfLog(ifData)
    
    return py_comm._set_response(req, ifData, piDate, piTime)

",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}