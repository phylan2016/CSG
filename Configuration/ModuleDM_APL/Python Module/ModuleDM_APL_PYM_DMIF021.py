{
  "Key": "DR1779695599821",
  "Name": "PYM_DMIF021",
  "Type": "Python Module",
  "Version": 25,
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
from psycopg2 import extras
from psycopg2.extras import execute_values
import requests
import json
from datetime import datetime, timedelta
import time
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
from collections import Counter

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ReqModelMaster
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# ==================== DM-IF021 ====================
def processDMIF021_Python(wflNm, instanceNm, piCode, url, userNm, userPwd, token, trgtFTime, trgtTTime, part_cd = None, style_cd = None) :
    methodNm = inspect.currentframe().f_code.co_name
    
    # 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0    
    #ifName = f\"procModule{piCode}\"
        
    # I/F Log 관련값 세팅
    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")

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

    # odata 요청용 URL
    #odata_url = \"http://203.228.101.197/digitalPCC/Server/odata/Method/method.ZX_IF_MODEL_TO_DM\"
    odata_url = url
    sap_auth = (userNm, userPwd)
    
    # [단계 1] Bearer 토큰을 header에 셋팅
    if not token: 
        errMsg = f\"[{methodNm}] have not token\"
        saveIFErrLog(wflNm, instanceNm, piCode, \"E\", errMsg)
        debug(errMsg)
        return

    headers = {
        \"Authorization\": f\"Bearer {token}\",
        \"Accept\": \"application/json\",
        \"Content-Type\": \"application/json\"
    }

    # [단계 2] 날짜 조건 계산 (sysdate - 1)
    #targetDate = trgtFTime if trgtFTime is not None and trgtFTime != '' else (datetime.now() - timedelta(days=1)).strftime('%Y%m%d')
#    targetDate = \"2025-12-01\"
    #debug(f\"target date = {targetDate}\")
    
#    modified_condition = f\">= '{targetDate}'\"

    # paging 기본정보 셋팅
    current_page = 1
    page_size = 5000
    all_data_to_db = [] 
    total_count = 0
    
    try:
        # JDBC 연결 문자열 가져오기
        debug(f\"[{methodNm}] Getting JDBC connection string...\")
        #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
        conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

        cursor = conn.cursor()
        debug(f\"[{methodNm}] DB Connection SUCCESS\")

        # [단계 1] POST Paging 루프
        while True:
            payload = {
                #\"modified_on\": f\">= '{targetDate}'\"
                \"page\": f\"{current_page}\",
                \"size\": f\"{page_size}\"
            }

            if trgtFTime is not None and trgtFTime != '':
                payload[\"modified_on_from\"] = f\">= '{trgtFTime}'\"

            if trgtTTime is not None and trgtTTime != '':
                payload[\"modified_on_to\"] = f\"<= '{trgtTTime}'\"

            if style_cd is not None:
                payload[\"style_cd\"] = style_cd

            if part_cd is not None:
                payload[\"part_cd\"] = part_cd

            # 1회 모든 자료 수신을 위해 payload reset
            #payload = {}
            debug(f\"payload={payload}\")
            
            response = requests.post(odata_url, json=payload, headers=headers, timeout=300)
            #response = requests.post(odata_url, data=json.dumps(payload), 
            #                         headers=headers, auth=sap_auth, timeout=30)
            
            if response.status_code != 200:
                piStat = \"E\"
                errMsg = f\"[{methodNm}] API 호출 실패: {response.status_code} - {response.text}\"
                break
                
            res_json = response.json()
            debug(f\"[{methodNm}] 응답 Body : \" + str(res_json))
            data_list = res_json.get(\"data\", [])
#            total_count = res_json.get(\"totalCount\", 0)
            total_count = len(data_list)

            if not data_list:
                break

            # [단계 2] 데이터 파싱 및 매핑 (한국 시간 변환 포함)
            now = datetime.now() + timedelta(hours=9)
            
            for item in data_list:
                # ISO 시간(UTC)을 한국 시간으로 변환
#                c_dt = (datetime.strptime(item['created_on'], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9))
                m_dt = (datetime.strptime(item['modified_on'], '%Y%m%d') + timedelta(hours=9))
                
                # DB 테이블 컬럼 순서에 맞게 튜플 구성
                row = (
                    item.get('style_cd'),               # style_cd
                    item.get('part_cd'),                # part_cd
                    item.get('cut_part_per_pairs'),     # cut_part_per_pairs
                    item.get('scp_part_per_pairs'),     #scp_part_per_pairs
                    item.get('scp_number_of_parts'),    # scp_number_of_parts
                    m_dt,                               # modified_on
                    item.get('part_name'),              # part_name
                    item.get('cut_layer'),              # cut_layer
                    item.get('cut_die'),                # cut_die
                    item.get('cut_pfc_number'),         # cut_pfc_number
#                    c_dt,                              # create_dttm
                    piCode,                             # piCode
                    piStat,                             # piStat
                    piDate,                             # piDate
                    piTime                              # piTime
                )
                all_data_to_db.append(row)

            debug(f\"[{methodNm}] Page {current_page} 완료: {len(all_data_to_db)} / {total_count} 건 수집 중...\")

            # 종료 조건 확인
            if len(all_data_to_db) >= total_count:
                break
            current_page += 1

        # [단계 3] PostgreSQL execute_values를 이용한 Bulk Upsert
        if all_data_to_db:
            
            # 중복 데이터 목록 추출
            # key: (col1, col2)
            counter = Counter((row[0], row[1]) for row in all_data_to_db)
            
            dup_list = []
            for k,v in counter.items():
                if v > 1:
                    dup_list.append((k[0], k[1], v))
            
            if len(dup_list) > 0:
                print(f\"duplicate list = {dup_list}\")
            
            # style_cd, part_cd 컬럼을 기준으로 modified_on 컬럼을 기준으로 최신 날짜 데이터를 남기도록 중복 제거
            result = {}
            
            for t in all_data_to_db:
                key = (t[0], t[1])  # 기준 컬럼 (여러 개)
                date = t[5]
                
                if key not in result or result[key][5] < date:
                    if key in result:
                        debug(f\"duplicated key => {key}\") 
                    result[key] = t

            # 중복 제거된 데이터
            final = list(result.values())
            #debug(f\"final data => {final}\") 
            
            # 대량Data 처리(sql명령어 1번에 전송)
            execute_values(cursor, SQL_DMIF021_UPSERT, all_data_to_db, page_size=1000)

            conn.commit()
            succCnt = total_count
            debug(f\"[{methodNm}] 최종 완료: 총 {len(all_data_to_db)}건이 DB에 반영되었습니다.\")

        ifData.resultCode = \"S\"
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(all_data_to_db))} 건 처리\"
        debug(f\"[{methodNm}] piStat = {ifData.resultCode} -> I/F 로그 성공 처리\")        
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] 실행 중 오류 발생: {e}\"
        errCnt = total_count
    
    finally: 
        if cursor is not None: 
            debug(f\"[{methodNm}] Closing cursor...\")
            cursor.close()
        if conn is not None: 
            debug(f\"[{methodNm}] Closing connection...\")
            conn.close()
        debug(f\"[{methodNm}] Database resources cleaned up\")

    debug(f\"[{methodNm}] DB INSERT/UPDATE 완료 | 총 처리 건수: {printIntPrettyFormat(total_count)}\" + 
          \" | 성공: {printIntPrettyFormat(succCnt)} | 실패: {printIntPrettyFormat(errCnt)}\")
          
    if piStat == \"E\":
        ifData.resultCode = piStat
        ifData.resultMsg = errMsg
        debug(errMsg)
        debug(f\"[{methodNm}] piStat = {piStat} -> I/F 로그 실패 처리\")
        
    #ifData.resData = strBody
    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] saveIfLog 결과: \" + str(rtn) + \" | traceID: \" + str(ifData.traceID))
    
    debug(f\"[{methodNm}] END | instanceNm: \" + instanceNm + \" | 최종 상태: \" + piStat)
    return",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a\\Configuration.zip"
}