{
  "Key": "DR1780636690935",
  "Name": "PYM_DMIF024",
  "Type": "Python Module",
  "Version": 22,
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
import inspect
import requests
import json
import decimal
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.Common_APL.PYM_WorkflowSet_Common as py_log

from datetime import datetime
from urllib.parse import urlparse
from psycopg2.extras import execute_values
from psycopg2.extras import RealDictCursor
from requests.auth import HTTPBasicAuth

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *



data_uri = \"/SAP__self.ReceiveScrapReturn\"


def processDMIF024_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_password, filters):

###    
    # 1. 초기값 및 로그용 시간 세팅
    CHUNK_SIZE = 1
    sap_host = None
    now = datetime.now()
    pi_date = now.strftime('%Y%m%d')
    pi_time = now.strftime('%H%M%S')
    #ifName = f\"process{piCode}\"
    methodNm = inspect.currentframe().f_code.co_name
    errMsg = None;
    successRows = 0
    failedRows = 0

    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")
    piStat = \"S\"
    
    # I/F Audit 정보 설정
    \"\"\"
    ifData = IfData_TI()
    req_dttm_full = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-3]  # 밀리초 3자리
    ifData.traceID = req_dttm_full[:8] + getTraceID()
    ifData.piCode = piCode
    ifData.baseYM = req_dttm_full[:6]
    ifData.reqTime = req_dttm_full
    ifData.resultCode = piStat
    ifData.resultMsg = \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    debug(f\"[{methodNm}] START | piCode: {piCode} | sap_id: {sap_id} | sap_password: {sap_password} | sap_client: {sap_client}\")
    debug(f\"base_url: {base_url} | service_uri: {service_uri}\")

    # SAP Session 설정
    session = requests.Session()
    session.auth = HTTPBasicAuth(sap_id, sap_password) # 세션 기본 인증 설정
    #debug(f\"session info : {session}\")
    
    # Token 요청용 서비스 루트 URL
    token_url = f\"{base_url}{service_uri}?sap-client={sap_client}\"
    sap_host = base_url.split(\"//\")[1].split(\"/\")[0]
    debug(f\"Token URL : {token_url}\")

    # [CSRF Token] 획득(매 회차마다 갱신)
    #debug(f\"[{methodNm}] token 요청\")
    #token_resp = session.get(token_url, headers={\"x-csrf-token\": \"fetch\", \"Host\": \"vhcnfcwdwd01.sap.changshininc.com:44381\"}, timeout=30, verify=False)
    token_resp = session.get(token_url, headers={\"x-csrf-token\": \"fetch\", \"Accept\": \"application/json\", \"Host\": sap_host}, timeout=30, verify=False)
    debug(f\"[{methodNm}] Token 요청 응답 ==> {token_resp}\")
    csrf_token = token_resp.headers.get(\"x-csrf-token\")                        
    debug(f\"[{methodNm}] token = {csrf_token}\")


    if token_resp.status_code not in [200, 201, 204]:
        errMsg = f\"[{methodNm}] 응답코드 : {token_resp.status_code}\"
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        return

    
    conn = None
    try:
        # 2. JDBC Connection 정보 파싱 및 연결
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

        cursor = conn.cursor()
        debug(f\"[{methodNm}] DB Connection SUCCESS\")

        # 4. SAP 전송 (일반 POST)
        headers = {
            \"x-csrf-token\": csrf_token,
            \"Content-Type\": \"application/json\",
            \"Accept\": \"application/json\"
        }


        iteration = 1
        while True:
            debug(f\"[{methodNm}] {iteration}회차 배치 처리 시작 ({CHUNK_SIZE}건 단위)\")
            
            # [SELECT] 데이터 수집 (SQL_DMIF024_GET 사전에 정의된 상수로 가정)
            cursor.execute(SQL_DMIF024_GET, (\"R\", CHUNK_SIZE))
            rows = cursor.fetchall()

            if not rows:
                debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")
                break

            # 3. 요청 JSON (IT_INPUT 형식) 조립
            payload = {}
            defectno = \"\"
            for r in rows:
                defectno = str(r[0])
                payload = {
                    \"defectno\":  str(r[0]),
                    \"proc_type\": str(r[1]),
                    \"budat\":     datetime.strptime(str(r[2]), '%Y%m%d').strftime('%Y-%m-%d'),
                    \"bldat\":     datetime.strptime(str(r[3]), '%Y%m%d').strftime('%Y-%m-%d'),
                    \"poid\":      str(r[4]),
                    \"apsid\":     str(r[5]),
                    \"matnr\":     str(r[6]),
                    \"werks\":     str(r[7]),
                    \"lgort\":     str(r[8]),
                    \"umwrk\":     str(r[9]),
                    \"umlgo\":     str(r[10]),
                    \"menge\":     float(r[11]),
                    \"meins\":     str(r[12]),
                    \"stylecd\":   str(r[13]), 
                    \"zcf_ebeln\": str(r[14]),
                    \"zcf_ebelp\": str(r[15]), 
                    \"lifnr\":     str(r[16]) if r[16] is not None else '',  
                    \"xmnga\":     float(r[17]) if r[17] is not None else 0.0,  
                    \"nachm\":     float(r[18]) if r[18] is not None else 0.0, 
                    \"dispdat\":   datetime.strptime(str(r[19]), '%Y%m%d').strftime('%Y-%m-%d') if r[19] is not None else None, 
                    \"disptim\":   datetime.strptime(str(r[20]), '%H%M%S').strftime('%H:%M:%S') if r[20] is not None else None,
                    \"resp_cd\":   str(r[21]) if r[21] is not None else '',
                    \"resp_qty\":  float(r[22]) if r[22] is not None else 0.0,
                    \"defectcd\":  str(r[23]) if r[23] is not None else '', 
                    \"defectnm\":  str(r[24]) if r[24] is not None else ''
                }
                                                    
                # 요청 바디 정의
                #debug(payload)

                json_body = json.dumps(payload, ensure_ascii=False)
                # 1. 파이썬 객체 상태 출력 (홑따옴표로 보임)
                #debug(f\"payload (Python Object) ==> {payload}\")
                
                # 2. JSON 문자열로 변환된 상태 출력 (쌍따옴표로 보임)
                #debug(f\"json_body (Actual JSON) ==> {json_body}\")

                # OData V4 Action URL
                # URI 내 defectno 값 입력/치환         
                post_url = f\"{base_url}{service_uri}{data_uri}?sap-client={sap_client}\"
                # debug(f\"POST URL : {post_url}\")

                #debug(f\"[{sap_client}] {post_url} {iteration}회차 배치 json = {json_body} 전송 시도 중...\")
                py_log.pythonLogData(piCode, f\"[{methodNm}] {iteration}회차 배치 전송 시도 중...\", f\"json = {json_body}\")
                response = session.post(post_url, data=json_body.encode('utf-8'), headers=headers, timeout=300, verify=False)

                #debug(f\"[{methodNm}] {iteration}회차 배치 응답{response}\")
                debug(f\"[{methodNm}] 응답코드 : {response.status_code}\")

                # 5. 결과 판단 및 DB 일괄 업데이트
                # Action 호출 성공 시 보통 200, 201 또는 204가 반환됩니다.
                current_status = 'S' if response.status_code in [200, 201, 204] else 'E'
               
                if current_status == 'E':
                    piStat = \"E\"
                    errMsg = f\"전송 실패: {response.status_code} - {response.text}\"
                    failedRows += len(rows)
                    #debug(errMsg)
                elif response.status_code in [200, 201]:
                    res_data = response.json()
                    debug(f\"[{methodNm}] 응답메세지 : {res_data}\")
                    successRows += len(rows)

                # PostgreSQL 결과 업데이트
                execute_values(cursor, SQL_DMIF024_SET, [(piCode, current_status, piDate, piTime, defectno)])
                conn.commit() 
                
                debug(f\"[{sap_client}] {iteration}회차 처리 완료 (상태: {current_status})\")
                iteration += 1

            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(successRows)} 건 처리, {printIntPrettyFormat(failedRows)} 건 실패\"
            debug(f\"{ifData.resultMsg}\")
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        #debug(errMsg)
        if conn:
            conn.rollback()
    finally:
        if conn:
            cursor.close()
            conn.close()
            
            
    if piStat == \"E\":
        ifData.resultCode = piStat
        ifData.resultMsg = errMsg
        debug(errMsg)
        #saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)
        debug(f\"[{methodNm}] piStat = {piStat} -> I/F 로그 실패 처리\")
    else:
        ifData.resultCode = \"S\"
        
    # 7. 최종 인터페이스 로그 저장
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")
    
    return",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from C:\\Users\\kim\\Desktop\\changshin\\New Folder\\a.zip"
}