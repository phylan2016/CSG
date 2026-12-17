{
  "Key": "DR1776757386140",
  "Name": "PYM_PLMIF002",
  "Type": "Python Module",
  "Version": 8,
  "Folder": "ModuleAPS_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "from fastapi import FastAPI, Query
from fastapi import HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
import json
import inspect

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleAPS_APL.APL_SQL_Functions import *
#from apl.ModuleAPS_APL.APL_SetRespAPS import *
from ultra.openapi.ModuleAPS.OpenApiAPS import ResPlmResourcePlan_D
from ultra.Common_Ultra.UFL_Audit import IfData_TI
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
from apl.Common_APL.APL_Constants import *


app = FastAPI(title=\"APS SAP Integration API\")

@app.get(\"/DR/APS/PlmResourcePlan\")

def processPLMIF002(wflNm, instanceNm, piCode, parameters):
    now = datetime.now()
    piTime = now.strftime('%H%M%S')
    piStat = \"R\"
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(f\"[{methodNm}] start....\")
    
    # I/F Audit 정보 설정
    \"\"\"
    ifData = IfData_TI()
    req_dttm_full = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-3]  # 밀리초 3자리    piDate = now.strftime('%Y%m%d')
    ifData.traceID = req_dttm_full[:8] + getTraceID()
    ifData.piCode = piCode
    ifData.baseYM = req_dttm_full[:6]
    ifData.reqTime = req_dttm_full
    ifData.resultCode = \"S\"
    ifData.resultMsg = \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    # parameters에서 offset 및 limit 추출
    offset = parameters.get('offset', 0)
    limit = parameters.get('limit', 0)
    
    # default response UDR 
    response = setCreateResponse()
    
    conn = None
    cursor = None
    try:
        #conn = get_db_connection()
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode)
        # 결과를 Dict 형태로 받기 위해 RealDictCursor 사용
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # 1. 데이터 추출 쿼리 실행        
        cursor.execute(SQL_PLMIF002_SEL, ( piStat, limit, offset))
        rows = cursor.fetchall()
        if not rows:
            body = {\"d\": {\"TotalCount\": 0, \"Offset\": offset, \"Limit\": limit, \"PlmResourcePlan\": []}}
            response.body = json.dumps(body, indent=4)
            raise Exception(f\"처리할 대상이 없습니다.\")
        
        total_count = rows[0]['tot_cnt']
        debug(f\"처리대상 total count : {total_count}\")
        
        # 2. JSON 응답 규격에 맞게 Key 명칭 변경 (PascalCase 매핑)
        plm_data = []
        update_keys = [] # 업데이트 대상 PK 리스트
        
        for r in rows:
            plm_data.append({
                \"Apsid\": r['apsid'], \"Werks\": r['werks'], \"OperationCode\": r['operation_code'],
                \"SubOperationCode\": r['sub_operation_code'], \"Building\": r['building'],
                \"Arbpl\": r['arbpl'], \"Line\": r['line'], \"MachinePrt\": r['machine_prt'],
                \"FromDate\": r['from_date'], \"ToDate\": r['to_date'], \"Company\": r['company'],
                \"ResourceType\": r['resource_type'], \"OverShortType\": r['over_short_type'],
                \"RetainQty\": float(r['retain_qty']), \"ActualQty\": float(r['actual_qty']),
                \"RequiredQty\": float(r['required_qty']), \"standardDailyCapa\": float(r['standard_daily_capa']),
                \"RequiredDailyCapa\": float(r['required_daily_capa']), \"CaoaAdjust\": float(r['caoa_adjust'])
            })
            # PK 항목들을 튜플로 저장
            update_keys.append((
                r['apsid'], r['werks'], r['operation_code'], r['sub_operation_code'],
                r['building'], r['arbpl'], r['line'], r['machine_prt'], r['from_date']
            ))
            
        # 3. 상태 업데이트 (pistat: 'R' -> 'S')
        # 추출된 데이터에 대해 즉시 업데이트를 수행하여 중복 추출 방지
        from psycopg2.extras import execute_batch
        execute_batch(cursor, SQL_PLMIF002_UP, update_keys)
        conn.commit() # 최종 반영

        # 4. 지정된 JSON 형식으로 반환
        body = { \"d\": { \"TotalCount\": total_count, \"Offset\": offset, \"Limit\": limit, \"PlmResourcePlan\": plm_data}}
        response.body = json.dumps(body, indent=4)
        
    except Exception as e:
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        ifData.resultCode = \"E\"
        ifData.errorMsg = errMsg
        ifData.resultMsg = str(e)
        debug(errMsg)
        
        if conn:
            conn.rollback() # 에러 발생 시 업데이트 취소
    
    finally:
        if conn:
            debug(f\"finally conn ==> {conn}\")
            cursor.close()
            conn.close()
        
    # 7. 최종 인터페이스 로그 저장
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")
    
    return response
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