{
  "Key": "DR1796779073079",
  "Name": "PYM_APSIF0072",
  "Type": "Python Module",
  "Version": 1,
  "Folder": "ModuleAPS_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import requests
import inspect
import psycopg2
import json
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.Common_APL.PYM_WorkflowSet_Common as py_log

from requests.auth import HTTPBasicAuth
from psycopg2.extras import execute_batch
from datetime import datetime
from decimal import Decimal
from apl.Common_APL.APL_Constants import *
# 기존 임포트 모듈 유지
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleAPS_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI



def processAPSIF0072(wflNm, instanceNm, piCode, base_url, uri, sap_id, sap_password, sap_client):
    methodNm = inspect.currentframe().f_code.co_name
    
    # 1. 초기값 및 로그용 시간 세팅
    CHUNK_SIZE = 10000
    sap_host = None
    now = datetime.now()
    pi_date = now.strftime('%Y%m%d')
    pi_time = now.strftime('%H%M%S')
    piStat = \"S\"
    successRows = 0
    failedRows = 0

    # I/F Audit 정보 설정
    ifData = createIFData(wflNm, instanceNm, piCode)

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm} | piCode: {piCode} | sap_id: {sap_id} | sap_pwd: {sap_password} | sap_client: {sap_client}\")

    conn, cursor = None, None
    try:
        # 2. JDBC Connection 정보 파싱 및 연결
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_APS, piCode)

        cursor = conn.cursor()
        debug(f\"[{methodNm}] DB Connection SUCCESS\")

        # 3. SAP Session 설정
        session = requests.Session()
        session.auth = HTTPBasicAuth(sap_id, sap_password) # 세션 기본 인증 설정
        #debug(f\"session info : {session}\")
        
        # OData V4 Action URL

        post_url = f\"{base_url}{uri}?sap-client={sap_client}\"
        # Token 요청용 서비스 루트 URL
        token_url = f\"{base_url}?sap-client={sap_client}\"
        sap_host = base_url.split(\"//\")[1].split(\"/\")[0]
        debug(f\"POST URL : {post_url} \")
        debug(f\"uri URL : {uri} \")
        debug(f\"Token URL : {token_url} \")
        
        iteration = 1
        while True:
            ifData = setIFDataSeqNo(ifData, iteration)
            debug(f\"[{methodNm}] {iteration}회차 배치 처리 시작 ({CHUNK_SIZE}건 단위)\")
            
            cursor.execute(SQL_APSIF0072_GET, (\"R\", CHUNK_SIZE))
            rows = cursor.fetchall()
            
            if not rows:
                debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")
                break

            # [CSRF Token] 획득(매 회차마다 갱신)
            #debug(f\"[{methodNm}] token 요청\")
            #token_resp = session.get(token_url, headers={\"x-csrf-token\": \"fetch\", \"Host\": \"vhcnfcwdwd01.sap.changshininc.com:44381\"}, timeout=30, verify=False)
            token_resp = session.get(token_url, headers={\"x-csrf-token\": \"fetch\", \"Host\": sap_host}, timeout=30, verify=False)
            debug(f\"[{methodNm}] Token 요청 응답 ==> {token_resp}\")
            csrf_token = token_resp.headers.get(\"x-csrf-token\")                        
            debug(f\"[{methodNm}] token = {csrf_token}\")

            # 3. 요청 JSON (IT_INPUT 형식) 조립
            input_list = []
            for row in rows:
                input_list.append({
                    \"apsid\"         : str(row[0]).strip(),
                    \"vbeln\"         : str(row[1]).strip(),  # LOTNO
                    \"roh_matnr\"     : str(row[2]).strip(),
                    \"badat\"         : datetime.strptime(str(row[3]),  '%Y%m%d').strftime('%Y-%m-%d'),
                    \"werks\"         : str(row[4]).strip(),
                    \"arbpl\"         : str(row[5]).strip(),
                    \"apsid_seq\"     : int(row[6]),
                    \"zvbeln\"        : str(row[7]).strip(),   # VBELN
                    \"auart\"         : str(row[8]).strip(),
                    \"zz_style\"      : str(row[9]).strip(),
                    \"menge\"         : float(row[10]),
                    \"meins\"         : str(row[11]).strip(),
                    \"zz_buy_date\"   : datetime.strptime(str(row[12]),  '%Y%m%d').strftime('%Y-%m-%d'),
                    \"zebeln\"        : str(row[13]).strip(),
                    \"zebelp\"        : str(row[14]).strip(),
                    \"roh_menge\"     : float(row[15]),
                    \"roh_meins\"     : str(row[16]).strip(),
                    \"mtart\"         : str(row[17]).strip(),
                    \"sobsl\"         : str(row[18]).strip() if row[18] is not None else \"\",
                    \"day_menge\"     : float(row[19]),
                    \"stlal\"         : str(row[20]).strip(),
                    \"picode\"        : str(row[21]).strip() if row[21] is not None else piCode,
                    \"pistat\"        : str(row[22]).strip() if row[22] is not None else 'R',
                    \"pidate\"        : str(row[23]).strip() if row[23] is not None else pi_date,
                    \"pitime\"        : str(row[24]).strip() if row[24] is not None else pi_time
                })

            # 요청 바디 정의
            payload = { \"IT_INPUT\": input_list }
            json_body = json.dumps(payload, ensure_ascii=False)
            # 1. 파이썬 객체 상태 출력 (홑따옴표로 보임)
            #debug(f\"payload (Python Object) ==> {payload}\")
            
            # 2. JSON 문자열로 변환된 상태 출력 (쌍따옴표로 보임)
            #debug(f\"json_body (Actual JSON) ==> {json_body}\")

            # 4. SAP 전송 (일반 POST)
            headers = {
                \"x-csrf-token\": csrf_token,
                \"Content-Type\": \"application/json\",
                \"Accept\": \"application/json\"
            }

            debug(f\"[{sap_client}] {post_url} {iteration}회차 배치 json = {json_body} 전송 시도 중...\")
            py_log.pythonLogData(piCode, f\"[{sap_client}] {post_url} {iteration}회차 배치 전송 시도 중...\", f\"json = {json_body}\")
            response = session.post(post_url, data=json_body.encode('utf-8'), headers=headers, timeout=300, verify=False)
            debug(f\"[{methodNm}] {iteration}회차 배치 응답{response}\")

            # 5. 결과 판단 및 DB 일괄 업데이트
            # Action 호출 성공 시 보통 200, 201 또는 204가 반환됩니다.
            current_status = 'S' if response.status_code in [200, 201, 204] else 'E'

            piStat = current_status
            ifData.resultCode = piStat
            if piStat == 'E':
                errMsg = f\"전송 실패: {response.status_code} - {response.text}\"

            update_list = [(piCode, piStat, pi_date, pi_time, (r[0], r[1], r[2], r[3], r[4], r[5], r[6])) for r in rows]

            # PostgreSQL 결과 업데이트
            debug(f\"[{methodNm}] update_list ==> {update_list}\")
            debug(f\"[{methodNm}] SQL_APSIF0072_SET ==> {SQL_APSIF0072_SET}\")

            execute_batch(cursor, SQL_APSIF0072_SET, update_list, page_size=1000)
            conn.commit() 

            if piStat == 'E':
                failedRows += len(update_list)
                ifData.resultMsg = f\"FAILED : 총 0 success, {printIntPrettyFormat(len(update_list))} failed\"
            else:
                successRows += len(update_list)
                ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(update_list))} success, 0 failed\"

            debug(f\"[{sap_client}] {iteration}회차 처리 완료 (상태: {piStat})\")
            iteration += 1
            saveIfLog(ifData)

        ifData = setIFDataSeqNo(ifData, iteration)
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(successRows)} 건 처리, {printIntPrettyFormat(failedRows)} 건 실패\"
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] CRITICAL ERROR: {str(e)}\"
        if conn:
            conn.rollback()
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

    if piStat == \"E\":
        ifData.resultCode = piStat
        ifData.errorMsg = errMsg
        debug(errMsg)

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
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}