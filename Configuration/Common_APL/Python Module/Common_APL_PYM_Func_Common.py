{
  "Key": "DR1776733957116",
  "Name": "PYM_Func_Common",
  "Type": "Python Module",
  "Version": 18,
  "Folder": "Common_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
from psycopg2.extras import execute_values
from datetime import datetime
import json
import traceback
import re
import json
import inspect

from bs4 import BeautifulSoup
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# 기능: JDBC 문자열에서 PostgreSQL 접속 정보를 추출해 psycopg2 연결을 만든다.
# 참조: Configuration/Database_APL/APL Code/Database_APL.APL_DB_Constraints의 getJdbcConnectionString()
def get_db_connection(dbType, dbName, piCode = None, throwable=True):
    methodNm = inspect.currentframe().f_code.co_name
    
    \"\"\"JDBC 문자열을 파싱하여 PostgreSQL 연결 객체를 반환\"\"\"
    jdbc_url = getJdbcConnectionString(dbType, dbName)
# 이 정규식은 socketTimeout을 필수로, connectTimeout은 선택값으로 읽는다.
    match = re.match(r'jdbc:postgresql://(?P<host>[^:]+):(?P<port>\\d+)/(?P<database>[^?]+)\\?user=(?P<user>[^&]+)&password=(?P<password>[^&]+)(?:&socketTimeout=(?P<socketTimeout>\\d+))(?:&connectTimeout=(?P<connectTimeout>\\d+))?', jdbc_url)
    #match = re.match(r'jdbc:postgresql://(?P<host>[^:]+):(?P<port>\\d+)/(?P<database>[^?]+)\\?user=(?P<user>[^&]+)&password=(?P<password>[^&]+)', jdbc_url)
    
#    debug(f\"connect with {dbName}: {jdbc_url}\")
    
# 기존 동작상 throwable=False일 때도 이후 match.group()을 사용한다.
    if not match:
        rtnMsg = \"Database info not found from DB Profile.\"
        pistat = \"E\"
        debug(f\"{methodNm} : {rtnMsg}\")
#            return _set_response(req, ifRtn, pistat, pidate, pitime)
        if throwable:
            raise Exception(f\"{methodNm} : Invalid JDBC format for {dbName}: {jdbc_url}\")

    try:
        conn = psycopg2.connect(
            host=match.group('host'),
            port=int(match.group('port')),
            database=match.group('database'),
            user=match.group('user'),
            password=match.group('password'),
            connect_timeout=match.group('connectTimeout'),
            keepalives=1,
            keepalives_idle=30,
            keepalives_interval=10,
            keepalives_count=5
        )

        if not conn:
            rtnMsg = f\"DB Connection Failed!\"
            
            #ifData = setReqLogUdr(piCode, None, None)
            #ifData.resultCode = \"E\"
            #ifData.resultMsg  = rtnMsg
            #saveIfLog(ifData)

            debug(rtnMsg)

            if throwable:
                raise Exception(f\"{rtnMsg}\")
    except Exception as e:
        rtnMsg = f\"{methodNm} : DB Connection excepted with {str(e)}\"

        #saveIFErrLog(None, None, piCode, \"E\", str(rtnMsg))
        debug(f\"{methodNm} Exception : {str(e)}\")
        debug(traceback.format_exc())
    
        if throwable:
            raise Exception(f\"{rtnMsg}\")
    
    return conn


# 기능: 입력값이 JSON으로 해석되는지 확인한다.
def is_json(data):
    try:
        json.loads(data)
        return True
    except (ValueError, TypeError):
        return False

# 기능: HTML 태그가 존재하는지 확인한다.
def is_html(data):
    try:
        soup = BeautifulSoup(data, \"html.parser\")
        return bool(soup.find())  # 태그가 하나라도 있으면 HTML로 판단
    except:
        return False


# 기능: 입력값을 JSON·HTML·기타 형식으로 분류한다.
# 참조: Configuration/Common_APL/Python Module/Common_APL.PYM_Func_Common의 is_html()
# 참조: Configuration/Common_APL/Python Module/Common_APL.PYM_Func_Common의 is_json()
def detect_format(data):
    if is_json(data):
        return FORMAT_JSON
    elif is_html(data):
        return FORMAT_HTML
    else:
        return FORMAT_UNKNOWN


# 💡 [추가] UTF-8 인코딩 에러 및 깨진 한글 자재명(Maktx) 방어 함수
# 기능: 문자열의 UTF-8 인코딩 불가 문자를 제거한다.
def clean_str(val):
    if val is None:
        return None
    if not isinstance(val, str):
        val = str(val)
    try:
        val.encode('utf-8')
        return val
    except UnicodeEncodeError:
        return val.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')



# 참조 UDR: Configuration/Common_Ultra/Ultra Format/Common_Ultra.UFL_Audit의 IfData_TI.
# 기능: 처리 결과를 JSON 응답과 감사 로그에 반영한다.
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Audit의 saveIFErrLog()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Audit의 saveIfLog()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_SetHTTP의 setCreateResponse()
def _set_response(req, ifData, piDate, piTime):
    methodNm = inspect.currentframe().f_code.co_name
    resp = setCreateResponse()
    piStat = ifData.resultCode
    
    # PiMesge 내용 결정 (오타 그대로 유지)
    if piStat == \"S\":
        pi_mesge = ifData.resultMsg if ifData.resultMsg else \"Success: All data inserted successfully\"
    else:
        pi_mesge = ifData.errorMsg if ifData.errorMsg else \"Failure: Data processing error\"

    resp.headers = {\"Content-Type\": [\"application/json\"], \"DR-message\": [pi_mesge]}
    
    # IF_STATUS 응답 구성 (PiMesge 필드 추가)
    if_stat = {
        \"PiCode\": ifData.piCode.strip(),
        \"PiStat\": piStat,
        \"PiDate\": piDate,
        \"PiTime\": piTime,
        \"PiMesge\": pi_mesge[:500]  # 최대 500자 제한
    }
    
    resp.body = json.dumps({\"d\": {\"IfStat\": if_stat}})

    if ifData.resultCode != \"S\":
        resp.statusCode = 500
        saveIFErrLog(ifData.wflNm, ifData.instance, ifData.piCode, ifData.resultCode, ifData.errorMsg)  
    else:
        resp.statusCode = 200
        rtn = saveIfLog(ifData)
        
    debug(f\"[{methodNm}] Response - PiStat: \" + piStat + \", PiMesge: \" + pi_mesge)
    req.response = resp
    return req



# 참조 UDR: Configuration/Common_Ultra/Ultra Format/Common_Ultra.UFL_Audit의 IfData_TI.
# 기능: 성공 시 조회 데이터와 IFSTAT을, 실패 시 IFSTAT만 응답하고 감사 로그를 남긴다.
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Audit의 saveIFErrLog()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_Func_Audit의 saveIfLog()
# 참조: Configuration/Common_APL/APL Code/Common_APL.APL_SetHTTP의 setCreateResponse()
def _set_response_with_data(req, ifData, piDate, piTime, result_data):
    methodNm = inspect.currentframe().f_code.co_name
    resp = setCreateResponse()
    piStat = ifData.resultCode
    
    # PiMesge 내용 결정 (오타 그대로 유지)
    if piStat == \"S\":
        pi_mesge = ifData.resultMsg if ifData.resultMsg else \"Success: All data inserted successfully\"
    else:
        pi_mesge = ifData.errorMsg if ifData.errorMsg else \"Failure: Data processing error\"

    resp.headers = {\"Content-Type\": [\"application/json\"], \"DR-message\": [pi_mesge]}
    
    # IF_STATUS 응답 구성 (PiMesge 필드 추가)
    if_stat = {
        \"PiCode\": ifData.piCode.strip(),
        \"PiStat\": piStat,
        \"PiDate\": piDate,
        \"PiTime\": piTime,
        \"PiMesge\": pi_mesge[:500]  # 최대 500자 제한
    }
    
    # Response Body 구성
    if result_data is not None and piStat == \"S\":
        # 성공: 조회된 데이터 + IFSTAT
        response_body = {
            \"d\": {
                **result_data,  # 5개 테이블 데이터
                \"IFSTAT\": if_stat
            }
        }
    else:
        # 실패: IFSTAT만
        response_body = {
            \"d\": {
                \"IFSTAT\": if_stat
            }
        }

    resp.body = json.dumps(response_body, ensure_ascii=False)

    if ifData.resultCode != \"S\":
        resp.statusCode = 500
        saveIFErrLog(ifData.wflNm, ifData.instance, ifData.piCode, ifData.resultCode, ifData.errorMsg)  
    else:
        resp.statusCode = 200
        rtn = saveIfLog(ifData)
        
    debug(f\"[{methodNm}] Response - PiStat: \" + piStat + \", PiMesge: \" + pi_mesge)
    req.response = resp
    return req
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1
}