{
  "Key": "DR1776987245243",
  "Name": "PYM_APSIF0045",
  "Type": "Python Module",
  "Version": 7,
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


from datetime import datetime
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModulePLM_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# Decimal 타입을 JSON으로 변환하기 위한 직렬화 클래스
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)


def processAPSIF0045(wflNm, instanceNm, piCode, url, token):
    methodNm = inspect.currentframe().f_code.co_name
    
    \"\"\"
    PostgreSQL 데이터를 추출하여 SAP PLM으로 Paging 전송
    \"\"\"
    page_size = 100  # 한 번에 보낼 데이터 수 (Limit)
    offset = 0
    total_processed = 0
    success_stat = 'S' # 전송 완료 상태
    
    # 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    pidate = \"\"; pitime = \"\"; piStat = \"R\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0; totCnt = 0;
    #ifName = f\"process{piCode}\"
        
    # I/F Log 관련값 세팅
    startDttm = datetime.now().strftime(\"%Y%m%d%H%M%S\")
    pidate  = datetime.now().strftime(\"%Y%m%d\")
    pitime  = datetime.now().strftime(\"%H%M%S\")

    \"\"\"    
    ifData = IfData_TI()
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode     = piCode
    ifData.baseYM     = reqDttm[:6]
    ifData.reqTime    = reqDttm
    ifData.resultCode = piStat
    ifData.resultMsg  = \"SUCCESS\"
    \"\"\"    
    ifData = createIFData(wflNm, instanceNm, piCode)

    try:
        # JDBC 연결 문자열 가져오기
        debug(f\"[{methodNm}] Getting JDBC connection string...\")
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode) 
        
        cur = conn.cursor(cursor_factory=RealDictCursor)
        debug(f\"[{methodNm}] DB Connection SUCCESS\")
        debug(f\"[{methodNm}] 데이터 추출 및 전송 시작...\")

        debug(f\"[{methodNm}] 처리대상 Data Lock..pstat R -> P\")
        cur.execute(SQL_APSIF0045_LOCK)
        totCnt = cur.rowcount
        debug(f\"[{methodNm}] 처리대상 Data 건수 : {totCnt}\")
        
        if totCnt >= 0:
            while True:
                debug(f\"[{methodNm}] offset : {offset} 처리 시작\")
                # 2. Paging 쿼리 실행
                cur.execute(SQL_APSIF0045_GET, (\"P\", page_size, offset))
                rows = cur.fetchall()
    
                if not rows:
                    debug(f\"[{methodNm}] 전송할 대상 데이터가 없습니다.\")
                    break
    
                try:
                    total_count = rows[0]['tot_cnt']
                except TypeError:
                    # 딕셔너리 접근 실패 시 튜플 인덱스로 재시도
                    total_count = rows[0][-1]
                
                # 3. JSON Payload 구성
                plm_resource_plan = []
                update_data_list = [] # 복합 PK 저장을 위한 리스트
                for r in rows:
                    # 튜플 형태로 PK 추출
                    pk_tuple = (
                        piCode, success_stat, pidate, pitime,
                        r['apsid'], r['werks'], r['operation_code'], r['sub_operation_code'], 
                        r['building'], r['arbpl'], r['line'], r['machine_prt'], r['from_date']
                    )
                    update_data_list.append(pk_tuple)
                    
                    # JSON Body 구성
                    plm_resource_plan.append({
                        \"Apsid\": str(r['apsid']),
                        \"Werks\": str(r['werks']),
                        \"OperationCode\": str(r['operation_code']),
                        \"SubOperationCode\": str(r['sub_operation_code']),
                        \"Building\": str(r['building']),
                        \"Arbpl\": str(r['arbpl']),
                        \"Tplnr\": str(r['line_tplnr']),
                        \"Line\": str(r['line']),
                        \"MachinePrt\": str(r['machine_prt'] or \"none\"),
                        \"FromDate\": str(r['from_date']),
                        \"ToDate\": str(r['to_date']),
                        \"Company\": str(r['company']),
                        \"ResourceType\": str(r['resource_type']),
                        \"OverShortType\": str(r['over_short_type']),
                        \"RetainQty\": float(r['retain_qty'] or 0),
                        \"ActualQty\": float(r['actual_qty'] or 0),
                        \"RequiredQty\": float(r['required_qty'] or 0),
                        \"standardDailyCapa\": float(r['standard_daily_capa'] or 0),
                        \"RequiredDailyCapa\": float(r['required_daily_capa'] or 0),
                        \"CaoaAdjust\": float(r['caoa_adjust'] or 0),
                        \"PiCode\" : piCode,
                        \"PiStat\" : success_stat,
                        \"PiDate\" : datetime.strptime(pidate, '%Y%m%d').strftime('%Y-%m-%d'),
                        \"PiTime\" : pitime
                    })
    
                # 2. SAP 전송 요청
                headers = {\"Authorization\": f\"Bearer {token}\", \"Accept\": \"application/json\", \"Content-Type\": \"application/json\"}
                payload = {\"d\": {\"TotalCount\": totCnt, \"Offset\": str(offset), \"Limit\": str(page_size), \"PlmResourcePlan\": plm_resource_plan}}
    
                # 4. HTTP POST 요청
                odata=json.dumps(payload, cls=DecimalEncoder)
                debug(f\"[{methodNm}] 전송 요청 Odata: {odata}\")
                response = requests.post(url, odata, headers=headers, timeout=60)
                debug(f\"[{methodNm}] 응답코드 : {response.status_code}\")
                
                # 3. 응답 결과에 따른 복합 PK 업데이트
                if response.status_code in [200, 201]:
                    try:
                        res_data = response.json()
                        debug(f\"[{methodNm}] 응답메세지 : {res_data}\")
                        
                        # res_data가 딕셔너리인지 확인 (문자열인 경우 방지)
                        if isinstance(res_data, dict):
                            debug(f\"[{methodNm}] 응답데이터 딕셔너리 임.\")
                            item_data = res_data.get(\"Item\", {})
                            
                            if item_data.get(\"result\") == \"SUCCESS\":
                                # 성공 시 업데이트 로직
                                execute_values(cur, SQL_APSIF0045_SET, update_data_list)
                                conn.commit()
                                debug(f\"[{methodNm}] [{offset + len(rows)}/{total_count}] 전송 및 업데이트 완료\")
                            else:
                                debug(f\"[{methodNm}] SAP 처리 실패: {item_data.get('message', 'No message')}\")
                                break
                        else:
                            debug(f\"[{methodNm}] 응답 형식이 딕셔너리가 아닙니다: {res_data}\")
                            break
                            
                    except ValueError:
                        piStat = \"E\"
                        errMsg = f\"[{methodNm}] JSON 파싱 에러 (응답 내용): {response.text}\"
                        ifData.resultCode = piStat
                        ifData.errorMsg = errMsg
                        debug(errMsg)
                        # JSON 형식이 아닌 응답(Plain Text 등)이 왔을 때
                        break
                else:
                    piStat = \"E\"
                    errMsg = f\"[{methodNm}] HTTP 에러 [코드: {response.status_code}]: {response.text}\"
                    ifData.resultCode = piStat
                    ifData.errorMsg = errMsg
                    debug(errMsg)
                    break
                
                total_processed += len(rows)
                offset += page_size
                debug(f\"[{methodNm}] 처리완료 정보 : 처리완료 건수 - {total_processed}건, 처리완료 offset - {offset}\")
                if offset >= total_count: break
    
        debug(f\"[{methodNm}] 최종 처리 완료: 총 {total_processed}건\")

    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] 예외 발생: {str(e)}\"
        ifData.resultCode = piStat
        ifData.errorMsg = errMsg
        debug(errMsg)
    finally:
        if 'cur' in locals() and cur:
            cur.close()
        if 'conn' in locals() and conn:
            conn.close()

    rtn = saveIfLog(ifData)    

    debug(f\"[{methodNm}] =========== 처리 완료 =============\")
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