{
  "Key": "DR1779929023178",
  "Name": "PYM_DMIF010T",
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
    "sourceCode": "import requests
import inspect
import psycopg2
import re
import urllib3
import collections
import oracledb as cx_Oracle
import python.Common_APL.PYM_Func_Common as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.ModuleDM_APL.PYM_DMIF010_Sub as dmif010_sub

from requests.auth import HTTPBasicAuth
from urllib.parse import urlparse, quote, unquote
from psycopg2.extras import execute_values
from datetime import datetime
from collections import Counter
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Func_Common import *

# SSL 경고 무시 (사내망 SAP 연결 시 필수)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def processDMIF010T_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, from_date, to_date, werks, filters):
    methodNm = inspect.currentframe().f_code.co_name

    debug(f\"[{methodNm}] start.....\")
    #piCode = \"DM-IF010\"
    #ifName = f\"process{piCode}\"


    # I/F Log 관련값 세팅
    ifData = createIFData(wflNm, instanceNm, piCode)
    seqNo = 0
    
    # 기본 변수 셋팅
    now = datetime.now()
    startTime = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-5]
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")
    piStat = \"S\"
  
    # Host 헤더 값 추출
    parsed_url = urlparse(base_url)
    host_name = parsed_url.netloc
    
    # 세션 설정 (인증 및 쿠키 유지)
    session = requests.Session()
    session.auth = HTTPBasicAuth(sap_id, sap_pwd)
    
    conn = None
    matnr_cnt = 0
    tupleCount = 0
    try:
        debug(f\"[{methodNm}] Getting JDBC connection string...\")
#        conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
        
        # 💡 UTF-8 클라이언트 인코딩 강제 명시 (psycopg2 인코딩 오류 방어)
        conn.set_client_encoding('UTF8')
        pg_cursor = conn.cursor()  # 💡 변수명을 pg_cursor로 변경하여 오라클 커서와 분리!
        debug(f\"[{methodNm}] DB Connection SUCCESS\")
        
        # filters로 1단계 요청인지 2단계요청인지 구분
        req_step = \"2\" if \"Matnr\" in filters else \"1\"
        materials = []
        
        service_url = f\"{base_url.rstrip('/')}/{service_uri.lstrip('/')}\"
        headers = {\"Accept\": \"application/json\", \"Host\": host_name}
        
        # --- [Step 1] 자재 목록 조회 ---
        if req_step == \"1\":
            dbconn = py_custom.getJDBCThickMode(CONST_COMMON, None, piCode)
            
            materials = []
            try:
                # cx_Oracle 커서는 ora_cursor 라는 별도의 명확한 이름으로 선언
                with cx_Oracle.connect(user=dbconn[0], password=dbconn[1], dsn=dbconn[2]) as connection:
                    with connection.cursor() as ora_cursor:
                        ora_cursor.execute(SQL_DMIF010T_MATNR_SEL)
                        # 오라클 자재코드 뒤쪽 char 공백 제거(.strip()) 처리 포함
                        materials = [row[0].strip() for row in ora_cursor.fetchall() if row[0]]
            
            except Exception as e:
                debug(f\"[🚨 Oracle DB 에러] 자재 번호 조회 중 오류 발생: {e}\")
                materials = []
            
            debug(f\"👉 추출된 자재 번호 개수: {len(materials)}건\")
            debug(f\"[{methodNm}] 1단계 자재 목록 조회 완료.\")
        
        else:
            decoded_filters = unquote(filters)
            debug(f\"[{methodNm}] decoded_filters ==> {decoded_filters}\")
            match_mat = re.search(r\"Matnr\\s+eq\\s+'([^']+)'\", decoded_filters)
            if match_mat:
                materials = [match_mat.group(1)]
            else:
                debug(f\"[{methodNm}] [Warning] 2단계 필터에서 Matnr을 추출할 수 없습니다.\")
                
        if not materials:
            debug(f\"처리할 자재 데이터가 없습니다.\")
            seqNo += 1
            ifData = setIFDataSeqNo(ifData, seqNo)
            ifData = setIFDataReqTime(ifData, startTime)
            ifData.resultMsg = f\"SUCCESS : 총 자재 수량 {printIntPrettyFormat(matnr_cnt)} 건, 총 자재 건 수 {printIntPrettyFormat(tupleCount)} 건 처리\"
            rtn = saveIfLog(ifData) 
            return 

        debug(f\"[{methodNm}] 2단계 총 {len(materials)}건의 자재 상세 처리 시작...\")
        
        index = 0
        max_batch_count= (1 * 10)
        matnr_list = \"\"

        for matnr in materials:
            debug(f\"[{methodNm}] 자재 {matnr} 상세 조회 중...\")
            index += 1
            matnr_cnt += 1

            matnr_list +=  (\" or \" if len(matnr_list) > 0 else \"\") + f\"Matnr eq '{matnr}'\"
            if index == max_batch_count:
                debug(f\"matnr list = {matnr_list}\")
                seqNo += 1
                ifData = setIFDataSeqNo(ifData, seqNo)
                tupleCount += dmif010_sub.batch_execute(service_url, sap_client, piCode, headers, conn, session, werks, matnr_list, index, ifData)
                index = 0
                matnr_list = \"\"

        if index > 0:
            seqNo += 1
            ifData = setIFDataSeqNo(ifData, seqNo)
            tupleCount += dmif010_sub.batch_execute(service_url, sap_client, piCode, headers, conn, session, werks, matnr_list, index, ifData)

        seqNo += 1
        ifData = setIFDataSeqNo(ifData, seqNo)
        ifData = setIFDataReqTime(ifData, startTime)
        ifData.resultMsg = f\"SUCCESS : 총 자재 수량 {printIntPrettyFormat(matnr_cnt)} 건, 총 자재 건 수 {printIntPrettyFormat(tupleCount)} 건 처리\"
    except Exception as global_e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] 시스템 오류: {str(global_e)}\"
        ifData.resultMsg = errMsg
        debug(errMsg)
        
        if conn: conn.rollback()
    finally:
        # 💡 [버그 수정] pg_cursor만 명확하게 해제하여 DPY-1006을 원천 예방합니다.
        if conn:
            pg_cursor.close()
            conn.close()

    #ifData.resData = strBody
    rtn = saveIfLog(ifData) 

    debug(f\"[{methodNm}] 프로세스 처리 완료....\")",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}