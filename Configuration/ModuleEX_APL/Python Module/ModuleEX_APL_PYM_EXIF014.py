{
  "Key": "DR1764225908765",
  "Name": "PYM_EXIF014",
  "Type": "Python Module",
  "Version": 47,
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
from ultra.openapi.ModuleEX.OpenApiEX import ReqCustomsDeclSend_D
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procModuleEX_IF014_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(\"=\" * 80)
    debug(f\"[{methodNm}] ===== procModuleEX_IF014_Python ENTRY =====\")
    debug(\"=\" * 80)
    debug(f\"[{methodNm}] Function called with:\")
    debug(f\"[{methodNm}]   wflNm: {wflNm}\")
    debug(f\"[{methodNm}]   instanceNm: {instanceNm}\")
    debug(f\"[{methodNm}]   piCode: {piCode}\")
    debug(f\"[{methodNm}]   req type: {type(req)}\")

    
    # 변수 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0

    ifData = createIFData(wflNm, instanceNm, piCode)            
    
    # 각 테이블별 카운트 초기화
    expmst_count = 0
    expmst_cont_count = 0
    expsub_count = 0
    expsub_detail_count = 0
    expsub_dtl_chm_count = 0
    
    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    piDate = startDttm[:8]
    piTime = time.strftime(\"%H%M%S\") + \"00\"

    # 요청 데이터 검증
    debug(f\"[{methodNm}] Validating request data...\")
    
    try:
        if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] No OpenAPIUDR found.\"
            ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile.\"
            debug(errMsg)
            return py_comm._set_response(req, ifData, piDate, piTime)           
        
        elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None: 
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] Invalid OpenAPIUDR data.\"
            ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
            debug(errMsg)
            return py_comm._set_response(req, ifData, piDate, piTime)
    
        d = req.openAPIUDR.d
        
        debug(f\"[{methodNm}] Extracting data from UDR...\")
        expmst_items = getattr(d, 'ReqExpMst', ReqCustomsDeclSend_D()) if hasattr(d, 'ReqExpMst') else []
        expmst_cont_items = getattr(d, 'ReqExpMstCont', ReqCustomsDeclSend_D()) if hasattr(d, 'ReqExpMstCont') else []
        expsub_items = getattr(d, 'ReqExpSub', ReqCustomsDeclSend_D()) if hasattr(d, 'ReqExpSub') else []
        expsub_detail_items = getattr(d, 'ReqExpSubDetail', ReqCustomsDeclSend_D()) if hasattr(d, 'ReqExpSubDetail') else []
        expsub_dtl_chm_items = getattr(d, 'ReqExpSubDtlChm', ReqCustomsDeclSend_D()) if hasattr(d, 'ReqExpSubDtlChm') else []
    
        debug(f\"[{methodNm}] Data counts - ReqExpMst: \" + str(len(expmst_items)) + 
                                                        \"ReqExpMstCont: \" + str(len(expmst_cont_items)) + 
                                                        \"ReqExpSub: \" + str(len(expsub_items)) + 
                                                        \"ReqExpSubDetail: \" + str(len(expsub_detail_items)) + 
                                                        \"ReqExpSubDtlChm: \" + str(len(expsub_dtl_chm_items)))
                                                        
        if not any([expmst_items, expmst_cont_items, expsub_items, expsub_detail_items, expsub_dtl_chm_items]): 
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] No valid data found.\"
            ifData.errorMsg = errMsg
            debug(errMsg)
            return py_comm._set_response(req, ifData, piDate, piTime)                                                           
        
        expmst_lst = []
        expmst_cont_lst = []
        expmst_cont_del_lst = []
        expsub_lst = []
        expsub_detail_lst = []
        expsub_dtl_chm_lst = []
        debug(\"pi info ===> \" + piCode + \" / \" + piStat + \" / \" + piDate + \" / \" + piTime);
        # ReqExpMst 데이터 리스트 구성(113)
        debug(f\"[{methodNm}] Building ReqExpMst list...\")
        for item in expmst_items:
            expmst_lst.append((
                item.DecBuho, item.DecKey1, item.DecKey2, item.DecChkD, item.DecKey, item.DecSendgu, # 6
                item.DecSrGu, item.DecScerr, item.DecExCod, item.DecExsang, item.DecExcusn, item.DecExSeq,  # 6
                item.DecExGu, item.DecGoCod, item.DecGoZip, item.DecGosang, item.DecGoname, item.DecGosano,  # 6
                item.DecGoSeq, item.DecGocusn, item.DecGoadd1, item.DecGoadd2, item.DecRoadCd, item.DecBuildCd,  # 6
                item.DecMaCod, item.DecMaZip, item.DecMacusn, item.DecMasang, item.DecIndGp, item.DecBybuho, # 6
                item.DecBysang, item.DecWwC, item.DecSinC1, item.DecSinC2, item.DecSinday, item.DecSinGu, # 6
                item.DecGreGu, item.DecGreJc, item.DecKjCod, item.DecIsocod, item.DecIsona, item.DecJukjeh, # 6
                item.DecJhGu, item.DecUsSc, item.DecUsYc, item.DecMaday, item.DecMulzip, item.DecMulsn, # 6
                item.DecLcNo, item.DecInvNo, item.DecFileno1, item.DecFileno2, item.DecTransu, item.DecTgN, # 6
                item.DecTgC, item.DecTpoN, item.DecTpoC, item.DecTsKrw, item.DecTsUsd, item.DecIndoC, item.DecKjKC, # 7
                item.DecKjKN, item.DecUnimC, item.DecUnimN, item.DecUnim, item.DecInsuC, item.DecInsuN, # 6
                item.DecInsure, item.DecUsname, item.DecUsday1, item.DecUsday2, item.DecSndGu, item.DecSndday, # 6
                item.DecReqNo, item.DecPasday, item.DecJubsud, item.DecHwayul, item.DecUsdhan, item.DecWrkday, # 6
                item.DecUserid, item.CreUser, item.CreYmd, item.CreTime, item.DecSjDay, item.DecImsiYn, # 6
                item.DecBansong, item.DecMrnYn, item.DecCarNo, item.DecSjUmd, item.DecOldGu, item.DecDutyGb, # 6
                item.DecContGb, item.DecBanib, item.DecKpYn, item.DecKrmk01, item.DecKrmk02, item.DecKrmk03, # 6
                item.DecKrmk04, item.DecKrmk05, item.DecKrmk06, item.DecKrmk07, item.DecKrmk08, item.DecKrmk09, # 6
                item.DecKrmk10, item.DecSemar, item.DecBwhCd, item.DecDepday, item.DecLineC, item.DecLineN, # 6
                item.DecShipN, item.DecInBwh, item.DecInNo, item.DecUcrNo, piCode, piStat, piDate, piTime # 8
            ))
        
        # ReqExpMstCont 데이터 리스트 구성(4)
        debug(f\"[{methodNm}] Building ReqExpMstCont list...\")
        for item in expmst_cont_items:
            expmst_cont_lst.append((
                item.DecKey, item.DecSeq, item.DecContNo, item.DecReqNo
            ))
        for item in expmst_cont_items:
            expmst_cont_del_lst.append((
                item.DecReqNo, 
            ))
            
        # ReqExpSub 데이터 리스트 구성(22)
        debug(f\"[{methodNm}] Building ReqExpSub list...\")
        for item in expsub_items:
            expsub_lst.append((
                item.DecKey, item.DecLineno, item.DecGueN1, item.DecGueN2, item.DecModel, 
                item.DecHsNo, item.DecSgC, item.DecSgN, item.DecSuC, item.DecSuN, item.DecSKrw, 
                item.DecSPai, item.DecPCod, item.DecWsjNo, item.DecWsjGg, item.DecWsjPo, 
                item.DecWsjBg, item.DecPoCod, item.DecPoN, item.DecKjGum, item.DecAttYn, item.DecReqNo, 
                piCode, piStat, piDate, piTime
            ))
                        
        # ReqExpSubDetail 데이터 리스트 구성(19)
        debug(f\"[{methodNm}] Building ReqExpSubDetail list...\")
        for item in expsub_detail_items:
            expsub_detail_lst.append((
                item.DecKey, item.DecLineno, item.DecSeq, item.DecGueke1, item.DecGueke2, item.DecGueke3, 
                item.DecGueke4, item.DecGueke5, item.DecGueke6, item.DecGueke7, item.DecGueke8, item.DecSbun1, 
                item.DecSbun2, item.DecSuN, item.DecSuC, item.DecDanga, item.DecAmount, item.DecJaecod, item.DecReqNo, 
                piCode, piStat, piDate, piTime
            ))    
                                                            
        # ReqExpSubDtlChm 데이터 리스트 구성(15)
        debug(f\"[{methodNm}] Building ReqExpSubDtlChm list...\")
        for item in expsub_dtl_chm_items:
            expsub_dtl_chm_lst.append((
                item.DecKey, item.DecLineno, item.DecGueNo, item.DecSeq, item.DecMsgCd, 
                item.DecMsgNa, item.DecMsgNo, item.DecMsgDa, item.DecBubCd, item.DecBubYn, 
                item.DecReason1, item.DecReason2, item.DecReason3, item.DecPumCd, item.DecReqNo, 
                piCode, piStat, piDate, piTime
            ))        
            
        debug(f\"[{methodNm}] List building completed - ReqExpMst: \" + str(len(expmst_lst)) + 
                                                                    \"ReqExpMstCont: \" + str(len(expmst_cont_lst)) + 
                                                                    \"ReqExpSub: \" + str(len(expsub_lst)) + 
                                                                    \"ReqExpSubDetail: \" + str(len(expsub_detail_lst)) + 
                                                                    \"ReqExpSubDtlChm: \" + str(len(expsub_dtl_chm_lst)))
        
        # 대상 Database 선택
        debug(f\"[{methodNm}] Getting database info...\")
        #trgtSystem = getDbInfo(CONST_KNET, CONST_SH)
        #trgtSystem = getDbInfo(CONST_KNET, CONST_SH_PROD)
        #trgtSystem = getDbProfile(CONST_KNET, CONST_SH, piCode)
        trgtSystem = getDbProfile(CONST_ECIS, None, piCode)
        
        if not trgtSystem:
            piStat = \"E\"
            ifData.resultCode = piStat
            ifData.errorMsg = \"Database info not found from getDbInfo.\"
            debug(f\"[{methodNm}] {ifData.errorMsg}\")
            return py_comm._set_response(req, ifData, piDate, piTime)
        
        debug(f\"[{methodNm}] Target Database:{trgtSystem}\")

        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        reqCnt = (len(expmst_items) + len(expmst_cont_items) + len(expsub_items) + 
                  len(expsub_detail_items) + len(expsub_dtl_chm_items))
        
        conn = None
        cursor = None
        
        try:
            #trgtSystem = trgtSystem.split(\"_\")[3]
            objectNm = \"Database\"
            
            # Database 연결
            debug(f\"[{methodNm}] Attempting database connection...\")
            #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_KNET, CONST_SH), 
            #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_KNET, CONST_SH_PROD), 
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
            
            #database = getJdbcConnStr(CONST_ECIS, None, piCode)
            #conn = cx_Oracle.connect(database)
            #, 
            #                        encoding=\"UTF-8\", 
            #                        nencoding=\"UTF-8\")
            debug(f\"[{methodNm}] Database connection SUCCESS\")
            
            cursor = conn.cursor()
            debug(f\"[{methodNm}] Cursor created\")
            
            # ReqExpMst 데이터 INSERT/UPDATE
            if expmst_lst:
                debug(f\"[{methodNm}] Starting ReqExpMst INSERT/UPDATE\")
                try:
                    cursor.prepare(SQL_EX014_EXPMST)
                    cursor.executemany(SQL_EX014_EXPMST, expmst_lst)
                    expmst_count = cursor.rowcount
                    succCnt += expmst_count
                    debug(f\"[{methodNm}] ReqExpMst: {printIntPrettyFormat(expmst_count)} records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] ReqExpMst INSERT/UPDATE ERROR: {str(e)}\"
                    ifData.errorMsg = errMsg
                    debug(errMsg)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    raise
                    
            # ReqExpMstCont 데이터 DELETE -> INSERT
            if expmst_cont_lst:
                debug(f\"[{methodNm}] Starting ReqExpMstCont DELETE/INSERT\")
                try:
                    # DELETE
                    debug(f\"[{methodNm}] Deleting existing ReqExpMstCont records...\")
                    cursor.prepare(SQL_EX014_EXPMST_CONT_DEL)
                    cursor.executemany(SQL_EX014_EXPMST_CONT_DEL, expmst_cont_del_lst)
                    deleted_count = cursor.rowcount
                    debug(f\"[{methodNm}] ReqExpMstCont: {printIntPrettyFormat(deleted_count)} records deleted\")
                    # INSERT
                    debug(f\"[{methodNm}] Inserting new ReqExpMstCont records...\")
                    cursor.prepare(SQL_EX014_EXPMST_CONT)
                    cursor.executemany(SQL_EX014_EXPMST_CONT, expmst_cont_lst)
                    expmst_cont_count = cursor.rowcount
                    succCnt += expmst_cont_count
                    debug(f\"[{methodNm}] ReqExpMstCont: {printIntPrettyFormat(expmst_cont_count)} records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] ReqExpMstCont DELETE/INSERT ERROR: {str(e)}\"
                    debug(errMsg)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    raise
                    
            # ReqExpSub 데이터 INSERT/UPDATE
            if expsub_lst:
                debug(f\"[{methodNm}] Starting ReqExpSub INSERT/UPDATE\")
                try:
                    cursor.prepare(SQL_EX014_EXPSUB)
                    cursor.executemany(SQL_EX014_EXPSUB, expsub_lst)
                    expsub_count = cursor.rowcount
                    succCnt += expsub_count
                    debug(f\"[{methodNm}] ReqExpSub: {printIntPrettyFormat(expsub_count)} records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] ReqExpSub INSERT/UPDATE ERROR: {str(e)}\"
                    debug(errMsg)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    raise
                    
            # ReqExpSubDetail 데이터 INSERT/UPDATE
            if expsub_detail_lst:
                debug(f\"[{methodNm}] Starting ReqExpSubDetail INSERT/UPDATE\")
                try:
                    cursor.prepare(SQL_EX014_EXPSUB_DETAIL)
                    cursor.executemany(SQL_EX014_EXPSUB_DETAIL, expsub_detail_lst)
                    expsub_detail_count = cursor.rowcount
                    succCnt += expsub_detail_count
                    debug(f\"[{methodNm}] ReqExpSubDetail: {printIntPrettyFormat(expsub_detail_count)} records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] ReqExpSubDetail INSERT/UPDATE ERROR: {str(e)}\"
                    debug(errMsg)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    raise
                    
            # ReqExpSubDtlChm 데이터 INSERT/UPDATE
            if expsub_dtl_chm_lst:
                debug(f\"[{methodNm}] Starting ReqExpSubDtlChm INSERT/UPDATE\")
                try:
                    cursor.prepare(SQL_EX014_EXPSUB_DTL_CHM)
                    cursor.executemany(SQL_EX014_EXPSUB_DTL_CHM, expsub_dtl_chm_lst)
                    expsub_dtl_chm_count = cursor.rowcount
                    succCnt += expsub_dtl_chm_count
                    debug(f\"[{methodNm}] ReqExpSubDtlChm: {printIntPrettyFormat(expsub_dtl_chm_count)} records inserted\")
                except cx_Oracle.DatabaseError as e:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] ReqExpSubDtlChm INSERT/UPDATE ERROR: {str(e)}\"
                    debug(errMsg)
                    saveIFErrLog(None, None, piCode, piStat, errMsg)
                    raise
                    
            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
            
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            debug(f\"[{methodNm}] Transaction committed successfully\")
            
            # 성공 메시지 구성
            ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처리 (ReqExpMst: {printIntPrettyFormat(len(expmst_lst))} , ReqExpMstCont: {printIntPrettyFormat(len(expmst_cont_lst))}, ReqExpSub: {printIntPrettyFormat(len(expsub_lst))} , ReqExpSubDetail: {printIntPrettyFormat(len(expsub_detail_lst))}, ReqExpSubDtlChm: {printIntPrettyFormat(len(expsub_dtl_chm_lst))})\"
            debug(f\"[{methodNm}] {ifData.resultMsg}\")
            
        except cx_Oracle.DatabaseError as e:
            piStat = \"E\"
            ifData.resultCode = piStat
            
            # 에러 메시지 구성
            errMsg = f\"[{methodNm}] Database Error: {str(e)}\"
            ifData.errorMsg = errMsg
            debug(errMsg)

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
                ifData.errorMsg = f\"Database Error: {errMsg[:300]}\"
                
            debug(ifData.errorMsg)
            
            if conn is not None:
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
            
        except Exception as e:
            piStat = \"E\"
            errMsg = f\"[{methodNm}] System Exception: {str(e)}\"
            ifData.errorMsg = errMsg
            
            ifData.resultCode = piStat
            ifData.errorMsg = f\"System Error: {str(e)[:300]}\"
            debug(errMsg)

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
        errMsg = f\"[{methodNm}] Outer Exception:{str(e)}\"
        ifData.errorMsg = errMsg

        ifData.resultCode = piStat
        ifData.errorMsg = f\"Outer Exception: {str(e)[:300]}\"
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
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\b.zip"
}