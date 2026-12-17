{
  "Key": "DR1765350761097",
  "Name": "PYM_DMIF010",
  "Type": "Python Module",
  "Version": 26,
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
import collections
import traceback
import psycopg2
import re
import urllib3
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.ModuleDM_APL.PYM_DMIF010_Sub as dmif010_sub

from requests.auth import HTTPBasicAuth
from urllib.parse import urlparse
from urllib.parse import quote
from urllib.parse import unquote
from collections import Counter
from psycopg2.extras import execute_values
from datetime import datetime
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Func_Common import *

# SSL 경고 무시 (사내망 SAP 연결 시 필수)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

\"\"\"
1단계> GET 메소드로 플랜트 코드(CONST_C200), 생성 또는 변경일자(Ersdaf ~ Ersdat)로 플랜트별 변경된 제품코드 수신
2단계> GET 메소드로 1단계에서 수신된 제품코드를 Loop를 돌면서 SAP로 요청하여 변경된 BOM 정보를 수신하여 DB에 반영
기타> 요청을 2단계만 할 경우도 있음(filters에 Matnr 키워드가 존재할 경우 2단계 요청으로 판단)
\"\"\"


#piCode = \"DM-IF010\"

def processDMIF010_Python(wflNm, instanceNm, piCode, base_url, service_uri, sap_client, sap_id, sap_pwd, from_date, to_date, werks, filters):
    methodNm = inspect.currentframe().f_code.co_name
    
    #ifName = f\"process{piCode}\"
    
    debug(f\"[{methodNm}] start.....\")
    
    # 기본 변수 셋팅
    now = datetime.now()
    startTime = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-5]     
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")
    piStat = \"S\"

    # I/F Log 관련값 세팅
    ifData = createIFData(wflNm, instanceNm, piCode)
    seqNo = 0
            
    # 2. Host 헤더 값 추출 (예: vhcnfcdsci.sap.changshininc.com:44300)
    parsed_url = urlparse(base_url)
    host_name = parsed_url.netloc
    
    # 3. 세션 설정 (인증 및 쿠키 유지)
    session = requests.Session()
    session.auth = HTTPBasicAuth(sap_id, sap_pwd)
    
    # 1단계 요청
    # Get URL : https://vhcnfcdsci.sap.changshininc.com:44300/sap/opu/odata/sap/ZMD_BOM_ODATA_SRV/BomDMInfoSet?$filter=Werks eq 'CONST_C200' and Ersdaf ge '20250714' and Ersdat le '20250714'&$format=json&$select=Werks, Zimat, Stlal
    # 2단계 요청
    # Get URL : https://vhcnfcdsci.sap.changshininc.com:44300/sap/opu/odata/sap/ZMD_BOM_ODATA_SRV/BomDMInfoSet?$filter=Werks eq 'CONST_C200' and Matnr eq 'DM8974400' and Stlal eq '02' &$format=json
    
    conn = None
    matnr_cnt = 0
    tupleCount = 0
    try:
         # 4. JDBC 파싱 및 연결 (정규식 및 그룹 이름 활용)
        debug(f\"[{methodNm}] Getting JDBC connection string...\")
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

        debug(f\"[{methodNm}] DB Connection SUCCESS\")
        
        # 1. filters로 1단계 요청인지 2단계요청인지 구분
        req_step = \"2\" if \"Matnr\" in filters else \"1\"
        materials = []
        stlals = []
        
        service_url = f\"{base_url.rstrip('/')}/{service_uri.lstrip('/')}\"
        headers = {\"Accept\": \"application/json\", \"Host\": host_name}
        
        # --- [Step 1] 자재 목록 조회 ---
        if req_step == \"1\":
            select_str = quote(\"Werks,Zimat,Stlal\", safe=',')
            step1_query = f\"{filters}&$format=json&$select={select_str}&sap-client={sap_client}\"
            step1_url = f\"{service_url}{step1_query}\"
            debug(f\"[{methodNm}] step1 자재목록 조회 중 url ==> {step1_url}\")
            resp1 = session.get(step1_url, headers=headers, verify=False, timeout=300)
            resp1.raise_for_status()    
            debug(f\"[{methodNm}] 1단계 자재 목록 조회 완료.\")
        
            # 자재 번호 리스트 추출
            results = resp1.json().get('d', {}).get('results', [])
            materials = [item['Zimat'] for item in results]
            stlals = [item['Stlal'] for item in results]        
        else:
            # filters = \"Werks%20eq%20%27CONST_C200%27%20and%20Matnr%20eq%20%27HM6804-005%27\"
            # URL 디코딩 (%20 -> 공백, %27 -> ')
            decoded_filters = unquote(filters)
            debug(f\"decoded_filters ==> {decoded_filters}\")
            # 결과: Werks eq 'CONST_C200' and Matnr eq 'HM6804-005'
            # 정규표현식으로 추출
            match_mat = re.search(r\"Matnr\\s+eq\\s+'([^']+)'\", decoded_filters)
            match_st = re.search(r\"Stlal\\s+eq\\s+'([^']+)'\", decoded_filters)
            if match_mat:
                debug(f\"[{methodNm}] match ==> {match_mat}\")
                materials = [match_mat.group(1)]
                # Stlal이 필터에 없으면 기본값 '01'을 사용한다.
                stlals = [match_st.group(1) if match_st else '01']
            else:
                # 필터 형식이 다를 경우를 대비해 전체 filters를 상세 조회에 직접 사용하도록 로직 조정 가능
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
        
        # 같은 대체 BOM 번호끼리 묶어 최대 10개 자재씩 상세 조회한다.
        max_batch_count = 10
        materials_by_stlal = {}
        \"\"\"
        •\t호출 URL: POST /sap/opu/odata/sap/ZMD_BOM_ODATA_SRV/$batch
        •\tHeader 설정: Content-Type: multipart/mixed; boundary=batch_1234
        \"\"\"

        # 자재와 Stlal의 대응을 유지하고, 빈 Stlal은 기존 기본값 '01'로 처리한다.
        for matnr, stlal in zip(materials, stlals):
            stlal = stlal or \"01\"
            materials_by_stlal.setdefault(stlal, []).append(matnr)

        for stlal, batch_materials in materials_by_stlal.items():
            for offset in range(0, len(batch_materials), max_batch_count):
                chunk = batch_materials[offset:offset + max_batch_count]
                # 실제 요청 직전에 자재별 진행 로그를 남긴다.
                for matnr in chunk:
                    debug(f\"[{methodNm}] 자재 {matnr} (BOM: {stlal}) 상세 조회 중...\")

                # GET 필터 예: (Matnr eq 'A' or Matnr eq 'B') and Stlal eq '02'.
                matnr_list = \" or \".join(
                    f\"Matnr eq '{matnr}'\"
                    for matnr in chunk
                )
                matnr_cnt += len(chunk)
                seqNo += 1
                ifData = setIFDataSeqNo(ifData, seqNo)
                debug(f\"[{methodNm}] matnr list = {matnr_list}\")
                debug(f\"[{methodNm}] BOM {stlal}, 배치 {seqNo}, 자재 {len(chunk)}건 상세 요청 시작\")
                # Stlal을 Sub에 명시적으로 전달한다. 실패 예외는 상위 except에서 기록한다.
                tupleCount += dmif010_sub.batch_execute(
                    service_url, sap_client, piCode, headers, conn, session,
                    werks, matnr_list, len(chunk), ifData, stlal=stlal
                )
                debug(f\"[{methodNm}] BOM {stlal}, 배치 {seqNo} 처리 완료, 누적 저장 {tupleCount}건\")

        # 모든 상세 배치가 정상 종료된 경우에만 최종 성공 로그를 구성한다.
        seqNo += 1
        ifData = setIFDataSeqNo(ifData, seqNo)
        ifData = setIFDataReqTime(ifData, startTime)
        ifData.resultMsg = f\"SUCCESS : 총 자재 수량 {printIntPrettyFormat(matnr_cnt)} 건, 총 자재 건 수 {printIntPrettyFormat(tupleCount)} 건 처리\"
    except Exception as global_e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] 시스템 오류: {str(global_e)}\"
        ifData.errorMsg = errMsg
        ifData.resultMsg = errMsg
        debug(errMsg)
        #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())

        if conn: conn.rollback()
    finally:
        if conn:
            conn.close()

    rtn = saveIfLog(ifData) 

    debug(f\"[{methodNm}] 프로세스 처리 완료....\")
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