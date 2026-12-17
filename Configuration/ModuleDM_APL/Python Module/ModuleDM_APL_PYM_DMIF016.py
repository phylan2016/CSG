{
  "Key": "DR1774837509401",
  "Name": "PYM_DMIF016",
  "Type": "Python Module",
  "Version": 17,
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

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ReqProductMaster
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# ==================== DM-IF016 Get Product Master 송신 Python ====================
def processDMIF016_Python(wflNm, instanceNm, piCode, url, userNm, userPwd, token, trgtFTime, trgtTTime) :
    methodNm = inspect.currentframe().f_code.co_name

    
    # 초기화
    objectNm = \"\"; trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\"
    startDttm = \"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\"
    piDate = \"\"; piTime = \"\"; piStat = \"S\"; errCode = \"\"; errMsg = \"\"
    reqCnt = 0; succCnt = 0; errCnt = 0    
    #ifName = f\"process{piCode}\"
        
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
    #odata_url = \"http://203.228.101.197/digitalPCC/Server/odata/Method/method.ZX_IF_Product_TO_DM\"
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
    #targetDate = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d') # yesterday yyyy-mm-dd
#    targetDate = \"2025-01-01\"
    #modified_condition = f\">= '{targetDate}'\"

    # paging 기본정보 셋팅
    current_page = 1
    page_size = 5000
    all_data_to_db = [] 
    total_count = 0

    conn, cursor = None, None        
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
                \"page\": f\"{current_page}\",
                \"size\": f\"{page_size}\"
                #\"modified_on\": f\">= '{targetDate}'\"
            }

            if trgtFTime is not None and trgtFTime != '':
                payload[\"modified_on\"] = f\">= '{trgtFTime}'\"

            debug(f\"[{methodNm}] request ==> {payload}\")
                        
            response = requests.post(odata_url, json=payload, headers=headers, timeout=30)
            #response = requests.post(odata_url, data=json.dumps(payload), 
            #                         headers=headers, auth=sap_auth, timeout=30)
            
            if response.status_code != 200:
                piStat = \"E\"
                errMsg = f\"[{methodNm}] API 호출 실패: {response.status_code} - {response.text}\"
                break
                
            res_json = response.json()
            debug(f\"[{methodNm}] 응답 Body : \" + str(res_json))
            data_list = res_json.get(\"data\", [])
            total_count = res_json.get(\"totalCount\", 0)

#            debug(f\"[{methodNm}] total_count : \" + total_count)
#            debug(f\"[{methodNm}] data_list : \" + data_list)
            
            if not data_list:
                break

            # [단계 2] 데이터 파싱 및 매핑 (한국 시간 변환 포함)
            now = datetime.now() + timedelta(hours=9)
            
            for item in data_list:
                # ISO 시간(UTC)을 한국 시간으로 변환
                c_dt = (datetime.strptime(item['created_on'], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9))
                m_dt = (datetime.strptime(item['modified_on'], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=9))
                
                # DB 테이블 컬럼 순서에 맞게 튜플 구성
                row = (
                    item.get('_product_code'),   # product_cd
                    item.get('_prod_factory'),    # product_factory
                    item.get('_br_prod_desc'),    # product_desc
                    item.get('_br_category'),     # nike_category
                    item.get('_br_dev_season'),   # dev_season
                    item.get('_br_dev_style'),    # dev_style
                    item.get('_br_dev_year'),     # dev_year
                    item.get('classification'),   # classification
                    item.get('_model_id'),        # model_id
                    c_dt,                         # create_dttm
                    m_dt,                         # update_dttm
                    piCode,                       # piCode
                    piStat,                       # piStat
                    piDate,                       # piDate
                    piTime                       # piTime
                )
                all_data_to_db.append(row)

            debug(f\"[{methodNm}] Page {current_page} 완료: {len(all_data_to_db)} / {total_count} 건 수집 중...\")

            # 종료 조건 확인
            if len(all_data_to_db) >= total_count:
                break
            current_page += 1

        # [단계 3] PostgreSQL execute_values를 이용한 Bulk Upsert
        if all_data_to_db:
            # 대량Data 처리(sql명령어 1번에 전송)
            execute_values(cursor, SQL_DMIF016, all_data_to_db, page_size=1000)

            conn.commit()
            succCnt = total_count
            debug(f\"[{methodNm}] 최종 완료: 총 {len(all_data_to_db)}건이 DB에 반영되었습니다.\")

    except Exception as e:
        errMsg = f\"[{methodNm}] 실행 중 오류 발생: {str(e)}\"
        piStat = \"E\"
        errorCnt = total_count
    
    finally: 
        if cursor is not None: 
            debug(f\"[{methodNm}] Closing cursor...\")
            cursor.close()
        if conn is not None: 
            debug(f\"[{methodNm}] Closing connection...\")
            conn.close()
        debug(f\"[{methodNm}] Database resources cleaned up\")

    debug(f\"[{methodNm}] DB INSERT/UPDATE 완료 | 총 처리 건수: \" + str(total_count) + 
          \" | 성공: \" + str(succCnt) + \" | 실패: \" + str(errCnt))
          
    if piStat == \"E\":
        ifData.resultCode = piStat
        ifData.resultMsg = errMsg
        debug(errMsg)
        debug(f\"[{methodNm}] piStat = E -> I/F 로그 실패 처리\")
    else:
        ifData.resultCode = \"S\"
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(total_count)} 건 처리\"
        debug(f\"[{methodNm}] piStat = S -> I/F 로그 성공 처리\")        
        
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