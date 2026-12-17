{
  "Key": "DR1765260505315",
  "Name": "PYM_DMIF015",
  "Type": "Python Module",
  "Version": 24,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import time
import json
#import traceback
import re
import inspect
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.Common_APL.PYM_Func_Common  as py_comm

from psycopg2.extras import execute_values
from datetime import datetime
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ReqProductionOrderDtl_D
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Database_APL.APL_DBConn_Custom  import *
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_Func_Audit import *


# ==================== DM-IF015 Production Order Detail 송신 Python ====================
def processDMIF015_Python(wflNm, instanceNm, piCode, req):
    
    # 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0    
    methodNm = inspect.currentframe().f_code.co_name
    rows_ins = 0; totalRows_ins = 0; successCnt_ins = 0; errorCnt_ins = 0
    
    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")

    # 테이블 카운트 초기화
    prod_dtl_count = 0

    # I/F Log 관련값 세팅
    ifData = createIFData(wflNm, instanceNm, piCode)
            
    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    piDate = startDttm[:8]
    piTime = time.strftime(\"%H%M%S\")

    # 요청 데이터 검증
    try:
        if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
            ifData.resultCode = \"E\"
            ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile.\"
            piStat = \"E\"
            debug(f\"[{methodNm}] No OpenAPIUDR found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)
                
        elif not hasattr(req.openAPIUDR, 'd') or req.openAPIUDR.d is None:  
            ifData.resultCode = \"E\"
            ifData.errorMsg = \"Invalid OpenAPIUDR data structure.\"
            piStat = \"E\"
            debug(f\"[{methodNm}] Invalid OpenAPIUDR data.\")
            return py_comm._set_response(req, ifData, piDate, piTime)    
        
        d = req.openAPIUDR.d
        prod_dtl_items = getattr(d, 'ProductionOrderDtl', ReqProductionOrderDtl_D()).Items if hasattr(d, 'ProductionOrderDtl') else []
        debug(f\"[{methodNm}] Data Counts - prod_dtl_items : \" + str(len(prod_dtl_items)))
        
        if not prod_dtl_items:
            ifData.resultCode = \"E\"
            ifData.errorMsg = \"No data found in any table.\"
            piStat = \"E\"
            debug(f\"[{methodNm}] No valid data found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)   
        
        prod_dtl_lst = []  # dmpd_prod_order_detail (PTYPE = F)
        
        # ProductionOrderDtl 데이터 리스트 구성
        for item in prod_dtl_items:
            row = (
                item.Poid, item.Apsid, item.Apsid, item.Plndt, item.Pseqe, item.Ptype, item.Werks, item.Matnr, item.Zdseq, item.Menge, #10
                item.Meins, item.Gamng, item.Arbpl, item.Lgort, item.Dsdat, item.Zdsht, item.Zdhh, item.Dispo, item.Disnm, item.Line, #10
                item.Lnnm, item.Zmac, item.Zmnm, item.Znauf, item.Znqua,  item.Nwerks, item.Narbpl, item.Zsize, item.Model, item.Mname, #10
                item.Style, item.Sname, item.Gender, item.Npart, item.Tpart, item.Mcs, item.Color, item.Tcolor, item.Mcs_opt, item.Bstmi, #10
                item.Zidnr, item.Maktx, item.Ziroh, item.Ebeln, item.Ebelp, item.Fline, item.Fdate, item.Farbpl, item.Stlal, item.Ztcount, #10
                item.Patnr, item.Zvendor_yn, item.Zext01, item.Zext02, item.Zext03,
                str(piDate), str(piTime), str(piCode), str(piStat) #4
            )
            prod_dtl_lst.append(row)
        debug(f\"[{methodNm}] List building completed - prod_dtl_lst: \" + str(len(prod_dtl_lst)))
        
        reqCnt = len(prod_dtl_lst)
        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        
        conn = None
        cursor = None
        
        try:
            # JDBC 연결 문자열 가져오기
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            #jdbc_string = getJdbcConnectionString(CONST_POSTGRE, CONST_MES)
            #jdbc_string = getJdbcConnectionString(CONST_POSTGRE, CONST_MESEDU)
            #jdbc_string = getJdbcConnStr(CONST_POSTGRE, CONST_MES, piCode)
            
            
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)                
            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            
            totalRows_F = len(prod_dtl_lst)
            reqCnt = totalRows_F
            
            # DB Insert_Update : mes.dmpd_prod_order_detail
            if prod_dtl_lst:
                debug(f\"[{methodNm}] Starting ProductionOrderDtl Insert (F)...\")
                try:
                    #cursor.executemany(SQL_DMIF015, prod_dtl_lst)
                    execute_values(cursor, SQL_DMIF015, prod_dtl_lst, page_size=1000)
                    count_F = cursor.rowcount
                    succCnt += count_F
                    prod_dtl_count += count_F
                    debug(f\"[{methodNm}] ProductionOrderDtl(F) inserted: \" + str(count_F) + \" rows\")
                except psycopg2.Error as e:
                    piStat = \"E\"
                    errCnt += totalRows_F
                    debug(f\"[{methodNm}] ProductionOrderDtl(F) Insert ERROR: \" + str(e))
                    raise

            # Commit
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            debug(f\"[{methodNm}] Commit SUCCESS\")
            
            # 프로시저 호출을 위해 autocommit 모드로 전환
            # 이 설정을 하면 psycopg2가 자동으로 BEGIN을 실행하지 않습니다.
            conn.autocommit = True
            
            #  mes.p_pdjb_create_prod_order_detail 프로시져 호출
            try:
                debug(f\"[{methodNm}] mes.p_pdjb_create_prod_order_detail() 프로시져 호출 시작...\")
                cursor.execute(\"CALL mes.p_pdjb_create_prod_order_detail()\")
                debug(f\"[{methodNm}] mes.p_pdjb_create_prod_order_detail() 프로시져 호출 종료...\")
            except Exception as e:
                # 에러 발생 시 로그만 남기고 다음 코드로 진행
                debug(f\"[{methodNm}] WARNING: mes.p_pdjb_create_prod_order_detail ERROR - \" + str(e))
            
            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")

            # 성공 메시지 구성
            #ifData.resultMsg = f\"Success: Total {printIntPrettyFormat(succCnt)} records insert/update (ProductionOrderDtl: {printIntPrettyFormat(totalRows_F)})\"
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(succCnt)} 건 처리\"
            debug(f\"[{methodNm}] {ifData.resultMsg}\")
        except psycopg2.Error as e:
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
            debug(errMsg)
            
            # 에러 코드별 상세 메시지 구성
            if hasattr(e, 'pgcode'):
                errCode = e.pgcode
                if errCode == '23505':  # unique_violation
                    ifData.errorMsg = \"Unique constraint violation: Duplicate data found\"
                elif errCode == '23502':  # not_null_violation
                    ifData.errorMsg = \"Cannot insert NULL: Required field missing\"
                elif errCode == '22P02':  # invalid_text_representation
                    ifData.errorMsg = \"Invalid data type: Check field values\"
                elif errCode == '22001':  # string_data_right_truncation
                    ifData.errorMsg = \"Value too large: Field value exceeds maximum length\"
                else:
                    ifData.errorMsg = \"Database Error [\" + str(errCode) + \"]: \" + errMsg
            else:
                ifData.errorMsg = \"Database Error: \" + errMsg
                
            debug(ifData.errorMsg)
            
            if conn: 
                conn.autocommit = False # 기본값 복구
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
            
        except Exception as e: 
            piStat = \"E\"
            ifData.resultCode = piStat
            errMsg = f\"[{methodNm}] System Exception: \" + str(e)
            ifData.errorMsg = \"System Error: \" + errMsg
            debug(errMsg)
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
        
        finally: 
            if cursor is not None: 
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn is not None: 
                conn.autocommit = False # 기본값 복구
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")
            debug(f\"[{methodNm}] Database resources cleaned up\")
        
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Exception: \" + str(e)
        ifData.resultCode = piStat
        ifData.errorMsg = errMsg
        debug(errMsg)

    #ifData.resData = strBody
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
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}