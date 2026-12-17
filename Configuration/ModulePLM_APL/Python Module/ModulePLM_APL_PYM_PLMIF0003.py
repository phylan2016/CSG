{
  "Key": "DR1786348314595",
  "Name": "PYM_PLMIF0003",
  "Type": "Python Module",
  "Version": 8,
  "Folder": "ModulePLM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import inspect
from psycopg2.extras import execute_values
from psycopg2.extras import RealDictCursor
import requests
import json
import decimal
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import time

from datetime import datetime
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModulePLM_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *
from ultra.openapi.ModulePLM.OpenApiPLM import SendLineEqptDispatchPlan_D


def processPLMIF0003_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    piStat = \"S\"

    ifData = createIFData(wflNm, instanceNm, piCode)    
    
    debug(f\"[{methodNm}] start......\")
    debug(\"========================================\")
    debug(f\"[{methodNm}] [파라미터] wflNm: \" + str(wflNm))
    debug(f\"[{methodNm}] [파라미터] instanceNm: \" + str(instanceNm))
    debug(f\"[{methodNm}] [파라미터] piCode: \" + str(piCode))
    debug(f\"[{methodNm}] [파라미터] req: \" + str(req))

    # 요청 데이터 검증
    debug(\"openAPIUDR ==> \" + str(req.openAPIUDR) + \", path: \" + req.path)
    if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
        debug(f\"[{methodNm}] [에러] No OpenAPIUDR found\")
        # ...
        
    d = req.openAPIUDR.d
    
    # ✅ 각 데이터 확인
    headNav_items = getattr(d, 'PLM002InputToHeadNav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToHeadNav') else []
    debug(f\"[{methodNm}] [PLM002InputToHeadNav] \" + str(len(headNav_items)) + \"건\")
    
    item1Nav_items = getattr(d, 'PLM002InputToItem1Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem1Nav') else []
    debug(f\"[{methodNm}] [PLM002InputToItem1Nav] \" + str(len(item1Nav_items)) + \"건\")
    
    item2Nav_items = getattr(d, 'PLM002InputToItem2Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem2Nav') else []
    debug(f\"[{methodNm}] [PLM002InputToItem2Nav] \" + str(len(item2Nav_items)) + \"건\")
    
    item3Nav_items = getattr(d, 'PLM002InputToItem3Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem3Nav') else []
    debug(f\"[{methodNm}] [PLM002InputToItem3Nav] \" + str(len(item3Nav_items)) + \"건\")
     ## 여기까지 디버그   
        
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
    piTime = time.strftime(\"%H%M%S\")

    # 요청 데이터 검증
    debug(\"openAPIUDR ==> \" + str(req.openAPIUDR) + \", path: \" + req.path)
    if not hasattr(req, 'openAPIUDR') or req.openAPIUDR is None:
        ifData.resultCode = \"E\"
        ifData.errorMsg = \"No OpenAPIUDR created. Check OpenAPI Profile for /DR/EX/TradePotal.\"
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
    headNav_items = getattr(d, 'PLM002InputToHeadNav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToHeadNav') else []
    item1Nav_items = getattr(d, 'PLM002InputToItem1Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem1Nav') else []
    item2Nav_items = getattr(d, 'PLM002InputToItem2Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem2Nav') else []
    item3Nav_items = getattr(d, 'PLM002InputToItem3Nav', SendLineEqptDispatchPlan_D()).results if hasattr(d, 'PLM002InputToItem3Nav') else []

    if not any([headNav_items, item1Nav_items, item2Nav_items, item3Nav_items]):
        ifData.resultCode = \"E\"
        ifData.errorMsg = \"No data found in HeadNav, Item1Nav, Item2Nav, or Item3Nav.\"
        piStat = \"E\"
        debug(f\"[{methodNm}] No valid data found.\")
        return py_comm._set_response(req, ifData, piDate, piTime)

    dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
    reqCnt = len(headNav_items) + len(item1Nav_items) + len(item2Nav_items) + len(item3Nav_items)

    plan_header = []
    plan_item = []
    plan_equipment = []
    plan_line = []

    for item in headNav_items:
        plan_header.append((
            item.Plnum, item.Plant, item.Tplnr, item.Chgty, item.Factory, item.Building, 
            item.Line, item.Arbpl, item.DueDat, item.IeNum, item.ReqDat, item.ReqUsr, 
            item.Status, item.Remarks, piCode, piStat, piDate, piTime
        ))

    for item in item1Nav_items:
        plan_item.append((
            item.Plnum, item.ItemNum, item.Tplnr, item.Chgty, item.Tplma, item.ZzMainprc, 
            item.ZzProcess, item.ZzPpmac, item.Status, item.Remarks
        ))

    for item in item2Nav_items:
        plan_equipment.append((
            item.Plnum, item.ItemNum, item.Tplnr, item.Equnr, item.Chgty, item.DueDat, 
            item.Status, item.Remarks, item.Submt
        ))

    for item in item3Nav_items:
        plan_line.append((
            item.Plnum, item.ItemNum, item.Submt, item.Tplnr, item.Quantity, item.DueDat, 
            item.Status, item.Remarks
        ))

    debug(f\"[{methodNm}] Plan Header: \" + str(len(plan_header)) + \", Plan Item: \" + str(len(plan_item)) +
          \", Plan Equipment: \" + str(len(plan_equipment)) + \", Plan Line: \" + str(len(plan_line)))

    conn = None
    cursor = None
    succCnt = 0
    try:
        objectNm = \"Database\"
        objectSeq = 0

        # Database 연결
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode) 
        debug(f\"[{methodNm}] DB Connection SUCCESS\")
    
        cursor = conn.cursor()

        header_count = 0
        item_count = 0
        eqpt_count = 0
        line_count = 0

        if plan_header:
            debug(f\"EXECUTE PLAN HEADER QUERY\")
            execute_values(cursor, SQL_PLMIF0003_HEAD_UPSERT, plan_header, page_size=1000)
            header_count = cursor.rowcount
            succCnt += header_count
            debug(f\"[{methodNm}] PLAN HEADER : \" + str(header_count) + \" records inserted\")

        if plan_item:
            debug(f\"EXECUTE PLAN ITEM QUERY\")
            execute_values(cursor, SQL_PLMIF0003_ITEM_UPSERT, plan_item, page_size=1000)
            item_count = cursor.rowcount
            succCnt += item_count
            debug(f\"[{methodNm}] PLAN ITEM : \" + str(item_count) + \" records inserted\")

        if plan_equipment:
            debug(f\"EXECUTE PLAN EQUIPMENT QUERY\")
            execute_values(cursor, SQL_PLMIF0003_EQPT_UPSERT, plan_equipment, page_size=1000)
            eqpt_count = cursor.rowcount
            succCnt += eqpt_count
            debug(f\"[{methodNm}] PLAN EQUIPMENT: \" + str(eqpt_count) + \" records inserted\")

        if plan_line:
            debug(f\"EXECUTE PLAN LINE QUERY\")
            execute_values(cursor, SQL_PLMIF0003_LINE_UPSERT, plan_line, page_size=1000)
            line_count = cursor.rowcount
            succCnt += line_count
            debug(f\"[{methodNm}] PLAN LINE : \" + str(line_count) + \" records inserted\")

        dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
        conn.commit()
        
        # 성공 메시지 구성
        ifData.resultMsg = f\"SUCCESS: 총 {printIntPrettyFormat(succCnt)} 건 처리 (Header: {printIntPrettyFormat(header_count)}, Item: {printIntPrettyFormat(item_count)}, Eqpt: {printIntPrettyFormat(eqpt_count)}, Line: {printIntPrettyFormat(line_count)})\"
        debug(f\"[{methodNm}] \" + ifData.resultMsg)

    except psycopg2.Error as e: 
        piStat = \"E\"
        errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
        
        if conn: 
            debug(f\"[{methodNm}] Rolling back transaction...\")
            conn.rollback()
            debug(f\"[{methodNm}] Transaction rolled back\")
            errorCount = reqCnt
    except Exception as e: 
        piStat = \"E\"
        errMsg = f\"[{methodNm}] Error: \" + str(e)
        #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
        
        if conn: 
            debug(f\"[{methodNm}] Rolling back transaction...\")
            conn.rollback()
            debug(f\"[{methodNm}] Transaction rolled back\")
            errorCount = reqCnt
    finally: 
        if cursor is not None: 
            debug(f\"[{methodNm}] Closing cursor...\")
            cursor.close()
        if conn is not None: 
            debug(f\"[{methodNm}] Closing connection...\")
            conn.close()
        debug(f\"[{methodNm}] Database resources cleaned up\")

    if piStat == \"E\": 
        ifData.resultCode = piStat   
        ifData.resultMsg = errMsg
        ifData.errorMsg = errMsg
        debug(errMsg)
        debug(f\"[{methodNm}] piStat = E → I/F 로그 실패 처리\")
    else: 
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(succCnt)} 건 처리\"
        debug(f\"[{methodNm}] piStat = S → I/F 로그 성공 처리\")
        #rtn = saveIfLog(ifData)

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