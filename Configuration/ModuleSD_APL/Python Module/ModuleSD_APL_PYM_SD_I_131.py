{
  "Key": "DR1793151714878",
  "Name": "PYM_SD_I_131",
  "Type": "Python Module",
  "Version": 4,
  "Folder": "ModuleSD_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import re
import json
import inspect
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import python.Common_APL.PYM_Func_Common  as py_comm

from datetime import datetime
from psycopg2.extras import execute_values
from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleSD_APL.APL_SQL_Functions import *
from ultra.openapi.ModuleSD.OpenApiSD import ReqUCCInfoNav;
from ultra.openapi.ModuleSD.OpenApiSD import ResUCCUPCInfo;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *

# ==================== SD-I-131 출고 스캔 정보 수신 Python ====================
def processSD_I_131_Python(wflNm, instanceNm, piCode, baBody, req):
    methodNm = inspect.currentframe().f_code.co_name

    # 1. 초기화 및 시간 설정
    strBody = baBody.decode(\"UTF-8\")
    now = datetime.now()
    piDate  = now.strftime(\"%Y%m%d\")
    piTime  = now.strftime(\"%H%M%S\")

    piStat = \"S\"
    statusCode = 0
    totalRows = 0; succRows = 0
    errMsg = \"\"

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    ifData = createIFData(wflNm, instanceNm, piCode)

    # 3. response body JSON 파싱
    try:
        udr = setCreateResUdr(strBody, ReqUCCInfoNav());
        items = udr.d.SuccessData if (udr and udr.d and udr.d.SuccessData) else []
        totalRows = len(items)
    except Exception as e:
        items = []
        piStat = \"E\"
        ifData.errorData = strBody
        errMsg = f\"[{methodNm}] JSON 파싱 에러: {str(e)}\"
        debug(errMsg)
        
    if not items:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] JSON Parse Error or No Data..\"
        ifData.resultCode, ifData.resultMsg = piStat, errMsg
        debug(errMsg)
    else:
        debug(f\"[{methodNm}] \" + str(instanceNm) + \" jsonDecodeUdr 후 udr => \" + str(type(udr)))
        
        conn = None
        cursor = None
        
        try:
            # 4. JDBC 파싱 및 연결 (정규식 및 그룹 이름 활용)
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            
            # 7. 신규 데이터 가공 및 Bulk Insert
            tem_lst = [
                (
                    item.Pistate, item.Pidate, item.Pitime, item.SDate, item.STime, item.Ebeln, item.Ebelp, item.Exidv, 
                ) for item in items 
            ]
            
            # Update/Insert 작업
            debug(f\"[{methodNm}] Update/Insert 실행\")
            page_size = 5000
            for i in range(0, len(tem_lst), page_size):
                batch = tem_lst[i : i + page_size]
                execute_values(cursor, SQL_SD_I_131_UPDATE, batch)
                
                # 각 배치 실행 후 rowcount 누적
                if cursor.rowcount != -1:
                    succRows = cursor.rowcount
       
            debug(f\"[{methodNm}] 요청건수 : {printIntPrettyFormat(totalRows)}, Update 건수 : {printIntPrettyFormat(succRows)}\")
            conn.commit()
            debug(f\"[{methodNm}] Commit 완료\")
                
        except Exception as e: 
            piStat = \"E\"
            ifData.resultCode = \"E\"
            errMsg = f\"[{methodNm}] Critical Error: {str(e)}\"
            ifData.errorMsg = errMsg
            ifData.resultMsg = str(e)
            if conn: conn.rollback()
            debug(errMsg)
            #debug(traceback.format_exc())
        finally: 
            if cursor:
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn: 
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")

    if piStat == \"S\":
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows)} 건 중 {printIntPrettyFormat(succRows)}처리\"
        statusCode = 200;
    else :
        statusCode = 500;

    # 9. 최종 로그 저장 및 반환
    debug(f\"[{methodNm}]UPDATE 건수: \" + str(succRows))
    
    ifData.resultCode = piStat
    ifData.resData = strBody
    #rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Update: {succRows}\")
    
    # 응답메세지
    resp = setCreateResponse()
    resp.headers = {\"Content-Type\": [\"application/json\"], \"DR-message\": [ifData.resultMsg]}    
    resp.body = json.dumps({\"d\": {\"rtnMsg\": ifData.resultMsg}})
    resp.statusCode =  statusCode
        
    req.response = resp
    
    return req",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}