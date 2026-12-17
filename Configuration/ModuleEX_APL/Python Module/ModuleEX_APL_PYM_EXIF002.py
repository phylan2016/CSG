{
  "Key": "DR1759280391032",
  "Name": "PYM_EXIF002",
  "Type": "Python Module",
  "Version": 23,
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
from ultra.openapi.ModuleEX.OpenApiEX import ReqOanego_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime


def procModuleEXIF002_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    piStat = \"S\"

    # 변수 초기화
    trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0
    objectNm = \"\"; objectSeq = 0; yyyyMM = \"\"
    
    # 각 테이블별 카운트 초기화
    master_count = 0; doc_count = 0; item_count = 0; blinfo_count = 0

    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    yyyyMM = startDttm[:6]
    piDate = startDttm[:8]  # YYYYMMDD (8자리)
    piTime = time.strftime(\"%H%M%S\") + \"00\"  # HHMMSS00 (8자리)

    ifData = createIFData(wflNm, instanceNm, piCode)    
    
    debug(f\"[{methodNm}] start......\")
    debug(\"========================================\")
    debug(f\"[{methodNm}] [파라미터] wflNm: \" + str(wflNm))
    debug(f\"[{methodNm}] [파라미터] instanceNm: \" + str(instanceNm))
    debug(f\"[{methodNm}] [파라미터] piCode: \" + str(piCode))
    debug(f\"[{methodNm}] [파라미터] req: \" + str(req))

    # 요청 데이터 검증
    if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile for /DR/EX/TradePotal.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)
        
    elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    debug(f\"openAPIUDR ==> {req.openAPIUDR}, path: {req.path}\")

    d = req.openAPIUDR.d
    
    # ✅ 각 데이터 확인
    oanego_if_items = getattr(d, 'OanegoIf', ReqOanego_D()).Items if hasattr(d, 'OanegoIf') else []
    debug(f\"[{methodNm}] [OanegoIf] \" + str(len(oanego_if_items)) + \"건\")
    
    oanego_doc_if_items = getattr(d, 'OanegoDocIf', ReqOanego_D()).Items if hasattr(d, 'OanegoDocIf') else []
    debug(f\"[{methodNm}] [OanegoDocIf] \" + str(len(oanego_doc_if_items)) + \"건\")
    
    oanego_item_if_items = getattr(d, 'OanegoItemIf', ReqOanego_D()).Items if hasattr(d, 'OanegoItemIf') else []
    debug(f\"[{methodNm}] [OanegoItemIf] \" + str(len(oanego_item_if_items)) + \"건\")
    
    oanego_blinfo_if_items = getattr(d, 'OanegoBlinfoIf', ReqOanego_D()).Items if hasattr(d, 'OanegoBlinfoIf') else []
    debug(f\"[{methodNm}] [OanegoBlinfoIf] \" + str(len(oanego_blinfo_if_items)) + \"건\")
     ## 여기까지 디버그
        
    if not any([oanego_if_items, oanego_doc_if_items, oanego_item_if_items, oanego_blinfo_if_items]):
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorMsg = \"No data found in OanegoIf, OanegoDocIf, OanegoItemIf, or OanegoBlinfoIf.\"
        debug(f\"[{methodNm}] {ifData.errorMsg}\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
    reqCnt = len(oanego_if_items) + len(oanego_doc_if_items) + len(oanego_item_if_items) + len(oanego_blinfo_if_items)

    master_lst = []
    doc_lst = []
    item_lst = []
    blinfo_lst = []

    # Master 데이터 리스트 구성
    for item in oanego_if_items:
        master_lst.append((
            item.SN, item.CompId, item.SendCode, item.SendSubCode, item.RcvCode, item.RcvSubCode,
            item.RcvName, item.DocNm, item.DocCd, item.DocIdt, item.DocFnctCd, item.DocRespTyCd,
            item.TransactionTypeCode, item.TransactionClassCode, item.TransactionClassText,
            item.ImporterTypeCode, item.BankCode, item.BankName, item.BankBranchName,
            item.BankCountryCode, item.ApplicationDate, item.PlannedSettlementDate, item.ValueDate,
            item.ExpireDate, item.ContractDate, item.ShippingDate, item.ContractNumber,
            item.PaymentTermsCode, item.PaymentTermsText, item.ApplicantIdentifier,
            item.ApplicantOrgName1, item.ApplicantOrgName2, item.ApplicantOrgName3,
            item.ApplicantAddressText1, item.ApplicantAddressText2, item.ApplicantAddressText3,
            item.SignatureOrgName, item.SignatureName, item.SignatureValueText, item.ImporterOrgName1,
            item.ImporterOrgName2, item.ImporterOrgName3, item.ImporterAddressText1,
            item.ImporterAddressText2, item.ImporterAddressText3, item.ImporterCountryCode,
            item.ForwarderOrgName1, item.ForwarderOrgName2, item.ForwarderOrgName3,
            item.InsuranceOrgName1, item.InsuranceOrgName2, item.InsuranceOrgName3,
            item.ContractAmount, item.ContractAmountCurrency, item.NegoTotalAmount,
            item.NegoTotalAmountCurrency, item.FobTotalAmount, item.FobTotalAmountCurrency,
            item.BankTransactionDescription1, item.BankTransactionDescription2,
            item.BankTransactionDescription3, item.BankTransactionDescription4,
            item.BankTransactionDescription5, item.IncotermsCode, item.IncotermsDescriptionText,
            item.LoadingCountryCode, item.LoadingLocationCode, item.LoadingLocationDescription,
            item.DestinationCountryCode, item.DestinationLocationCode,
            item.DestinationLocationDescription, item.ReshipmentCountryCode,
            item.ReshipmentLocationCode, item.ReshipmentLocationDescription,
            item.DeliveryCountryCode, item.DeliveryLocationDescription,
            item.CarrierVehicleIdentifier1, item.CarrierVehicleIdentifier2,
            item.CarrierVehicleTypeCode1, item.CarrierVehicleTypeCode2, item.CarrierMrnIdentifier1,
            item.CarrierMrnIdentifier2, item.CarrierVehicleName1, item.CarrierVehicleName2,
            item.TotalDocQuantity, item.ContractDocQuantity, item.ExportDeclarationDocQuantity,
            item.CommercialInvoiceDocQuantity, item.PackingListDocumentQuantity,
            item.BlDocumentQuantity, item.AwbDocumentQuantity, item.AdditionalDocument1,
            item.AdditionalDocument2, item.AdditionalDocument3, item.AdditionalDocument4,
            item.AdditionalDocument5, item.IfSeq, item.IfFlag, item.ErpStatus, item.InsertDate,item.Bpid
        ))

    # Doc 데이터 리스트 구성
    for item in oanego_doc_if_items:
        doc_lst.append((
            item.SN, item.DocSn, item.IfSeq, item.ExportDeclarationIdentifier,
            item.CommercialInvoiceIdentifier, item.ExportDeclarationPresentDate,
            item.CommercialInvoiceDate, item.TotalAmount, item.TotalAmountCurrency,
            item.NegoAmount, item.NegoAmountCurrency, item.FobAmount, item.FobAmountCurrency,
            item.HsCode, item.ItemName, item.ItemWeight, item.ItemWeightUnit,
            item.ItemQuantity, item.ItemQuantityUnit
        ))

    # Item 데이터 리스트 구성
    for item in oanego_item_if_items:
        item_lst.append((
            item.SN, item.DocSn, item.ItemSn, item.IfSeq, item.DescriptionText1,
            item.DescriptionText2, item.DescriptionText3, item.DescriptionTextCurr,
            item.DescriptionText4, item.DescriptionTextUnit, item.DescriptionText5
        ))

    # BLInfo 데이터 리스트 구성
    for item in oanego_blinfo_if_items:
        blinfo_lst.append((
            item.SN, item.DocSn, item.BlInfoSn, item.IfSeq, item.BlIdentifier,
            item.AwbIdentifier, item.ShippingDate
        ))

    debug(f\"[{methodNm}] Master: \" + str(len(master_lst)) + \", Doc: \" + str(len(doc_lst)) +
          \", Item: \" + str(len(item_lst)) + \", Blinfo: \" + str(len(blinfo_lst)))

    conn = None
    cursor = None
    try:
        objectNm = \"Database\"
        objectSeq = 0

        # Database 연결
        #jdbc_str = getJdbcConnectionString(CONST_KNET, CONST_CSG)
        #jdbc_str = getJdbcConnStr(CONST_KNET, CONST_CSG, piCode)
#         conn = cx_Oracle.connect(getJdbcConnectionString(CONST_KNET,CONST_SH_PROD))
        #debug(f\"[{methodNm}] JDBC String: \" + str(jdbc_str))
        #conn = cx_Oracle.connect(jdbc_str)
        
        dbconn = py_custom.getJDBCThickMode(CONST_KNET, CONST_CSG, piCode)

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

        # Master 데이터 INSERT
        if master_lst:
            cursor.prepare(SQL_EXIF002_INS)
            cursor.executemany(SQL_EXIF002_INS, master_lst)
            master_count = cursor.rowcount
            succCnt += master_count
            debug(f\"[{methodNm}] OANEGO_IF: \" + str(master_count) + \" records inserted\")

        # Doc 데이터 INSERT
        if doc_lst:
            cursor.prepare(SQL_EXIF002_IDOC_INS)
            cursor.executemany(SQL_EXIF002_IDOC_INS, doc_lst)
            doc_count = cursor.rowcount
            succCnt += doc_count
            debug(f\"[{methodNm}] OANEGO_DOC_IF: \" + str(doc_count) + \" records inserted\")

        # Item 데이터 INSERT
        if item_lst:
            cursor.prepare(SQL_EXIF002_ITEM_INS)
            cursor.executemany(SQL_EXIF002_ITEM_INS, item_lst)
            item_count = cursor.rowcount
            succCnt += item_count
            debug(f\"[{methodNm}] OANEGO_ITEM_IF: \" + str(item_count) + \" records inserted\")

        # BLInfo 데이터 INSERT
        if blinfo_lst:
            cursor.prepare(SQL_EXIF002_BLINFO_INS)
            cursor.executemany(SQL_EXIF002_BLINFO_INS, blinfo_lst)
            blinfo_count = cursor.rowcount
            succCnt += blinfo_count
            debug(f\"[{methodNm}] OANEGO_BLINFO_IF: \" + str(blinfo_count) + \" records inserted\")

        dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
        conn.commit()
        
        # 성공 메시지 구성
        ifData.resultMsg = f\"SUCCESS: 총 {getIntPrettyFormat(succCnt)} 처리 (Master: {getIntPrettyFormat(len(master_lst))}, Doc: {getIntPrettyFormat(len(doc_lst))}, Item: {getIntPrettyFormat(len(item_lst))}, BLInfo: {getIntPrettyFormat(len(blinfo_lst))})\"
        debug(f\"[{methodNm}] \" + ifData.resultMsg)

    except cx_Oracle.DatabaseError as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"Database Error: \" + str(e)
        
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

        debug(f\"[{methodNm}] {errMsg}\")
            
        if conn is not None:
            conn.rollback()
            debug(f\"[{methodNm}] Transaction rolled back\")
        errCnt = reqCnt
        
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"Exception: \" + str(e)
        ifData.resultCode = piStat
        ifData.errorMsg = errMsg
        debug(f\"[{methodNm}] {errMsg}\")
        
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

    return py_comm._set_response(req, ifData, piDate, piTime)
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