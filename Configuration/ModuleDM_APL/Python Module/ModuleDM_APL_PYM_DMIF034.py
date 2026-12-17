{
  "Key": "DR1793776435750",
  "Name": "PYM_DMIF034",
  "Type": "Python Module",
  "Version": 2,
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
from psycopg2.extras import execute_values
import time
from datetime import datetime
import json
#import traceback
import re
import inspect

import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi .ModuleDM.OpenApiDM import ReqDispatchingBottomStationList_D
from ultra.Common_Ultra.UFL_Audit import IfData_TI



# ==================== DM-IF034 Dispatching Bottom Station List 수신 Python ====================
def processDMIF034_Python(wflNm, instanceNm, piCode, req):
    
    # 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0    
    methodNm = inspect.currentframe().f_code.co_name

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
        DispatchingBottomStationListItems = getattr(d, 'DispatchingBottomStationListSet', ReqDispatchingBottomStationList_D()).Items if hasattr(d, 'DispatchingBottomStationListSet') else []
        debug(f\"[{methodNm}] Data Counts - DispatchingBottomStationListItems : \" + str(len(DispatchingBottomStationListItems)))
        
        if not DispatchingBottomStationListItems:
            ifData.resultCode = \"E\"
            ifData.errorMsg = \"No data found in any table.\"
            piStat = \"E\"
            debug(f\"[{methodNm}] No valid data found.\")
            return py_comm._set_response(req, ifData, piDate, piTime)   
        
        DispatchingBottomStationListItems_lst = []
        
        # DispatchingBottomStationList 데이터 리스트 구성
        #     INSERT INTO mes.dmif_erp_dispatching_station
        #     ( budat, shift, plant, work_center, line_cd, zmac, station_lr, station_no, station_type, mac_layer, 
        #       equip_id, station_id, pidate, pitime, picode, pistat) VALUES %S  
        for item in DispatchingBottomStationListItems:
            row = (
                item.Budat, item.Zdsht, item.Werks, item.Arbpl, item.Line, item.Zmac, item.Zch04, 
                item.Station, item.Station_type, item.Layer, item.Equnr, item.Stn_num, 
                piDate, piTime, piCode, piStat 
            )
            
            DispatchingBottomStationListItems_lst.append(row)
        debug(f\"[{methodNm}] List building completed - DispatchingBottomStationListItems_lst: \" + str(len(DispatchingBottomStationListItems_lst)))
        
        reqCnt = len(DispatchingBottomStationListItems_lst)
        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        
        conn = None
        cursor = None
        
        try:
            # JDBC 연결 문자열 가져오기
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
                        
            # DB Insert_Update : mes.dmif_erp_dispatching
            if DispatchingBottomStationListItems_lst:
                debug(f\"[{methodNm}] Starting DispatchingBottomStationList Insert...\")
                try:
                    execute_values(cursor, SQL_DMIF034_PY, DispatchingBottomStationListItems_lst, page_size=1000)
                    succCnt = reqCnt 
                    debug(f\"[{methodNm}] DispatchingBottomStationList inserted: {reqCnt} rows\")
                except psycopg2.Error as e:
                    piStat = \"E\"
                    errCnt = reqCnt
                    debug(f\"[{methodNm}] DispatchingBottomStationList Insert ERROR: \" + str(e))
                    raise
            
            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")

            # Commit
            debug(f\"[{methodNm}] Committing transaction...\")
            conn.commit()
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(reqCnt)} 건 처리\"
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
                    ifData.errorMsg = \"Database Error [\" + str(errCode) + \"]: \" + errMsg[:200]
            else:
                ifData.errorMsg = \"Database Error: \" + errMsg[:300]
                
            ifData.errorMsg = ifData.errorMsg
            ifData.resultCode = piStat    
            debug(ifData.errorMsg)
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction rolled back\")
            errCnt = reqCnt
            
        except Exception as e: 
            piStat = \"E\"
            
            errMsg = f\"[{methodNm}] System Exception: \" + str(e)
            ifData.errorMsg = errMsg
            ifData.resultCode = piStat        
            debug(errMsg)

            ifData.resultCode = piStat
            ifData.errorMsg = \"System Error: \" + str(e)[:300]
            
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
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")
            debug(f\"[{methodNm}] Database resources cleaned up\")
        
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Outer Exception: \" + str(e)
        ifData.errorMsg = errMsg
        ifData.resultCode = piStat        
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
  "Comment": "DB 후처리 부분 삭제"
}