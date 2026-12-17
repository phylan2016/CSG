{
  "Key": "DR1793238630433",
  "Name": "PYM_DMIF032",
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
    "sourceCode": "import requests
import inspect
import psycopg2
import json
import re

import python.Common_APL.PYM_Func_Common  as py_comm
import python.Common_APL.PYM_WorkflowSet_Common as py_log
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from requests.auth import HTTPBasicAuth
from psycopg2.extras import execute_values
from datetime import datetime
from decimal import Decimal, InvalidOperation
from apl.Common_APL.APL_Constants import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Common_APL.APL_SetHTTP import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI

# ==================== DM-IF032 Mold Group Mapping Python ====================
def processDMIF032_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd):
    methodNm = inspect.currentframe().f_code.co_name
    
    # 1. 초기값 및 로그용 시간 세팅
    CHUNK_SIZE = 10000
    sap_host = None
    now = datetime.now()
    pi_date = now.strftime('%Y%m%d')
    pi_time = now.strftime('%H%M%S')
    piStat = \"S\"
    succRows = 0
    failedRows = 0

    # I/F Audit 정보 설정
    ifData = createIFData(wflNm, instanceNm, piCode)

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm} | piCode: {piCode} | sap_id: {sap_id} | sap_pwd: {sap_pwd} | sap_client: {sap_client}\")
    debug(f\"[{methodNm}] base_url: {base_url}\")
    debug(f\"[{methodNm}] service_uri: {service_uri}\")

    conn, cursor = None, None
    try:
        # 2. JDBC Connection 정보 파싱 및 연결
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_APS, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

        cursor = conn.cursor()
        debug(f\"[{methodNm}] DB Connection SUCCESS\")

        # 3. SAP Session 설정
        session = requests.Session()
        session.auth = HTTPBasicAuth(sap_id, sap_pwd) # 세션 기본 인증 설정
        #debug(f\"session info : {session}\")
        
        # OData V4 Action URL (GET)
        # 전체 URL : https://vhcnfcdsci.sap.changshininc.com:44300/sap/opu/odata/sap/ZMD_MAT_ODATA_SRV/MatFGInputSet
        # base_url : (SAP_LOADBALANCE_BASE_URL)https://vhcnfcdsci.sap.changshininc.com:44300
        # service_uri : /sap/opu/odata/sap/ZMD_MAT_ODATA_SRV/MatFGInputSet
        post_url = f\"{base_url}{service_uri}?sap-client={sap_client}\"
        debug(f\"POST URL : {post_url}\")
        token_url = f\"{base_url}{service_uri}?sap-client={sap_client}\"
        debug(f\"Token URL : {token_url}\")
        sap_host = base_url.split(\"//\")[1].split(\"/\")[0]
        debug(f\"sap_host : {sap_host}\")


        iteration = 1
        while True:
            # 회차별 인터페이스 시퀀스 세팅 및 시작 로그
            ifData = setIFDataSeqNo(ifData, iteration)
            debug(f\"[{methodNm}] {iteration}회차 배치 처리 시작 ({CHUNK_SIZE}건 단위)\")

            # [1] PostgreSQL에서 대상 데이터 CHUNK_SIZE만큼 추출
            cursor.execute(SQL_DMIF032_SEL, (\"R\", CHUNK_SIZE))
            rows = cursor.fetchall()

            # [1-1] 더 이상 처리할 데이터가 없으면 무한 루프 안전 탈출
            if not rows:
                debug(f\"[{methodNm}] 더 이상 처리할 데이터가 없습니다.\")

                # 프로세스 실행결과 테이블에 최종 정보를 저장할 필요 없음
                break

            debug(f\"[{methodNm}] 의 조회 건수 : {len(rows)}\")

            # [2] [CSRF Token] 획득 (매 회차마다 SAP 클라이언트 상태 갱신)
            try:
                token_resp = session.head(
                    token_url, 
                    headers={\"x-csrf-token\":\"fetch\", \"Accept\":\"application/json\", \"Connection\":\"keep-alive\", \"User-Agent\":\"PostmanRuntime/7.43.0\"}, 
                    timeout=30, 
                    verify=False
                )
                debug(f\"[{methodNm}] Token 요청 응답 ==> {token_resp}\")
                csrf_token = token_resp.headers.get(\"x-csrf-token\")                        
                debug(f\"[{methodNm}] token = {csrf_token}\")

                # 토큰 획득에 실패한 경우 전송 단계를 건너뛰고 오류로 마킹하기 위한 예외 발생
                if token_resp.status_code not in [200, 201, 204]:
                    raise requests.exceptions.RequestException(\"SAP로부터 유효한 CSRF 토큰을 수신하지 못했습니다.\")
                elif not csrf_token:
                    raise requests.exceptions.RequestException(\"SAP로부터 유효한 CSRF 토큰을 수신하지 못했습니다.\")
            except requests.exceptions.RequestException as token_err:
                # SAP CSRF 토큰 획등 실패로 배치 프로세스 실행 중단
                piStat = \"E\"
                errMsg = f\"토큰 획득 실패로 인해 {iteration}회차 전송 불가: {str(token_err)}\"
                debug(f\"[{methodNm}] {errMsg}\")
                break

            # [3] 요청 JSON (IT_INPUT 형식) 조립
            input_list = []
            for row in rows:
                # [3-1] 자주 쓰는 값 추출 및 기본 Strip 처리
                #       무결성 확보: DB에서 어떤 필드에 NULL(None)이 들어오더라도 TypeError나 AttributeError로 프로그램이 중단 방지.
                #       if_id가 어떤 이유로든 비어있거나(None), 숫자가 아닌 문자열이 잘못 들어오는 경우 int() 변환 과정에서 전체 루프가 터질(ValueError) 가능성 방지

                row_mold_id    = str(row[0]).strip() if row[0] is not None else ''
                row_mold_name  = str(row[1]).strip() if row[1] is not None else ''
                row_atnam      = str(row[2]).strip() if row[2] is not None else ''
                row_atwrt      = str(row[3]).strip() if row[3] is not None else ''

                # 삭제 건은 SAP에 빈 문자열로 전송
                if row[4] == 'X':
                    row_mold_name = ''
                    row_atwrt = ''
                
                # [3-2] Decimal 및 숫자형 변환 (JSON 전송을 위해 최종적으로 float 변환 적용)
                #       JSON 직렬화 호환: unit_price와 lead_time을 선제적으로 float 변환하여, 이후 json.dumps() 등을 사용할 때 직렬화 에러의 발생 방지.
                #try: 
                #     row_unit_price = float(row[6]) if row[6] is not None else 0.0
                #except (TypeError, ValueError):
                #     row_unit_price = 0.0
                #     
                #try:
                #     row_lead_time = float(row[7]) if row[7] is not None else 0.0
                #except (TypeError, ValueError):
                #     row_lead_time = 0.0

                # [3-3] 날짜 및 시간 포맷 변환 (안전한 문자열 슬라이싱 방식)
                #      최적화된 성능: 날짜/시간 변환에 무거운 객체 연산 대신 문자열 슬라이싱을 사용하여 수천, 수만 건의 로우(Rows) 작업 가능으로 지연 방지.
                # '20261023' -> '2026-10-23'
                #raw_date = str(row[9]).strip() if row[9] is not None else ''
                #row_create_date = f\"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:8]}\" if len(raw_date) == 8 else raw_date
                
                # '143000' -> '14:30:00'
                #raw_time = str(row[10]).strip() if row[10] is not None else ''
                #row_create_time = f\"{raw_time[:2]}:{raw_time[2:4]}:{raw_time[4:6]}\" if len(raw_time) == 6 else raw_time
                
                # [3-4] 인터페이스 공통/기본값 필드 안전 처리 (None 방지 가드 추가)
                #row_picode = str(row[11]).strip() if row[11] is not None else piCode
                #row_pistat = str(row[12]).strip() if row[12] is not None else 'R'
                #row_pidate = str(row[13]).strip() if row[13] is not None else pi_date
                #row_pitime = str(row[14]).strip() if row[14] is not None else pi_time

                # [3-5] 리스트에 딕셔너리 추가
                input_list.append({
                    \"MATNR\"  : row_mold_id,
                    \"MAKTX\"  : row_mold_name,
                    \"ATNAM\"  : row_atnam,
                    \"ATWRT\"  : row_atwrt,
                })

            # [4] SAP으로 요청하기 위한 JSON 바디 생성
            #     \"d\" 아래에 results\" 만 존재하는 경우 : payload = { \"results\": input_list }
            #     \"d\" 아래에 그룹명(MatFGInputToInfoNav)이 하나 더 존재하는 경우 : 
            payload = {
                \"d\": {
                    \"MATNR\": \"\",
                    \"MatFGInputToInfoNav\": {
                        \"results\": input_list
                    }
                }
            }
            # [4-1] 한글이나 특수문자가 깨지지 않도록 ensure_ascii=False 적용
            json_body = json.dumps(payload, ensure_ascii=False)

            # 4-1. 파이썬 객체 상태 출력 (홑따옴표로 보임)
            #debug(f\"payload (Python Object) ==> {payload}\")
            
            # 4-2. JSON 문자열로 변환된 상태 출력 (쌍따옴표로 보임)
            #debug(f\"json_body (Actual JSON) ==> {json_body}\")

            # [5] SAP 전송 (일반 POST)
            # [5-1] 전송 정보 생성
            headers = {
                \"x-csrf-token\": csrf_token,
                \"Content-Type\": \"application/json\",
                \"Accept\": \"application/json\"
            }

            #debug(f\"[{sap_client}] {post_url} {iteration}회차 배치 json = {json_body} 전송 시도 중...\")
            py_log.pythonLogData(piCode, f\"[{sap_client}] {post_url} {iteration}회차 배치 전송 시도 중...\", f\"json = {json_body}\")

            # 네트워크 예외 상황을 완벽히 통제하기 위한 초기화 가드
            response = None
            current_status = 'E'
            errMsg = 'SAP 으로 데이터 송신 중 알수 없는 에러 발생'

            # [5-2] 전송 작업 수행
            try: 
                # 대용량 처리를 위해 전송 최대시간을 5분(timeout=300) 으로 설정
                # post_url = f\"{base_url}{sap_client}?sap-client={sap_client}\"
                response = session.post(
                    post_url,
                    data=json_body.encode('utf-8'), 
                    headers=headers, 
                    timeout=300,
                    verify=False
                )
                debug(f\"[{methodNm}] {iteration}회차 배치 응답{response}\")

                # 송신 결과 생성
                # Action 호출 성공 시 보통 200, 201 또는 204가 반환됩니다.
                if response.status_code in [200, 201, 204]:
                    current_status = 'S'
                    errMsg = '' 
                else:
                    current_status = 'E' 
                    # 너무 긴 에러 바디 방지를 위해 앞 500자만 슬라이싱하여 저장
                    errMsg = f\"전송 실패: HTTP {response.status_code} - {response.text[:500]}\"
            except requests.exceptions.RequestException as net_err:
                # 네트워크 끊김, 타임아웃, DNS 에러 발생 시 프로그램 crash 방지
                current_status = 'E'
                errMsg = f\"네트워크 통신 오류 발생: {str(net_err)[:500]}\"
                debug(f\"[{methodNm}] 인터페이스 통신 실패 ==> {errMsg}\")

            # 상태값 최종 동기화
            piStat = current_status
            ifData.resultCode = piStat

            # 송신 중 에럴 발생시 로그메시지 생성 및 출력
            if piStat == 'E':
                # 실패 로그 남기기 및 알림 프로세스 연동 가능 구간
                py_log.pythonLogData(piCode, f\"[{sap_client}] {iteration}회차 배치 전송 최종 실패\", errMsg)

                errMsg = f\"전송 실패: {response.status_code} - {response.text}\"

            # [6] 소스 DB의 전송결과 데이터에 대해 일괄 업데이트
            # [6-1] 데이터 적재 (튜플 구조 엄격화 및 안전 가드 추가)
            #       r[0] : master.dmbs_mold_group_mapping테이블의 PK는 'mold_id' 이므로 첫번째 값을 조회조건으로 사용
            update_list = [(piStat, piCode, pi_date, pi_time, r[0]) for r in rows if r[0] is not None]

            # [6-2] 소스 DB (PostgreSQL) 일괄 업데이트 실행 (Bulk Update)
            if update_list:
                try:
                    debug(f\"[{methodNm}] Update/Insert 실행\")

                    for i in range(0, len(update_list), CHUNK_SIZE):
                        batch = update_list[i : i + CHUNK_SIZE]
                        execute_values(cursor, SQL_DMIF032_UPDATE, batch, template=\"(%s, %s, %s, %s, %s)\")

                        # 각 배치 실행 후 rowcount 누적
                        if cursor.rowcount != -1:
                            succRows += cursor.rowcount

                    debug(f\"[{methodNm}] 요청건수 : {printIntPrettyFormat(len(update_list))}, Update 건수 : {printIntPrettyFormat(succRows)}\")
                    conn.commit()
                    debug(f\"[{methodNm}] PostgreSQL {len(update_list)}건 일괄 상태 업데이트 완료 ('{current_status}')\")

                except Exception as db_err:
                    errMsg = f\"[{methodNm}] PostgreSQL의 소스 테이블 일괄 상태 업데이트 실패 [{piStat}, {iteration}] ==> {db_err}\"
                    debug(errMsg)
                    debug(f\"[{methodNm}] PostgreSQL의 소스 테이블 일괄 상태 업데이트 실패 레코드 목록 [{piStat}, {iteration}] ==> {update_list}\")
                    # page_size에 의해 에러 발생 전에 등록되었던 정보에 대해 업데이트 취소 수행 필요.
                    conn.rollback()
                    # 소스 DB 접속 불량으로 프로제스 종료 수행
                    # 다음 프로세스 수행시 업데이트 에러 발생한 데이터는 제전송 되며, 타겟은 중복데이터 처리 기능을 보유하고 있는 것으로 가정
                    ifData.resultCode = 'E'
                    ifData.errorMsg = errMsg
                    break

            # 7. 실행결과 로그 저장
            if piStat == 'E':
                failedRows += len(update_list)
                ifData.resultMsg = f\"FAILED : 총 {printIntPrettyFormat(len(update_list))} 건 실패\"
            else:
                succRows += len(update_list)
                ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(update_list))} 건 처리\"

            debug(f\"[{sap_client}] {iteration}회차 처리 완료 (상태: {piStat})\")
            iteration += 1
            saveIfLog(ifData)

        ifData = setIFDataSeqNo(ifData, iteration)
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(succRows)} 건 처리, {printIntPrettyFormat(failedRows)} 건 실패\"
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

    # 8. 최종 인터페이스 로그 저장
    saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 최종상태: {ifData.resultCode} | traceID: {ifData.traceID}\")
    
    return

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