{
  "Key": "DR1784535543790",
  "Name": "PYM_DMIF025",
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
    "sourceCode": "import psycopg2
import inspect
import time
import json
#import traceback
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from psycopg2.extras import execute_values
from datetime import datetime
from psycopg2.extras import RealDictCursor


from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ReqProdOrderHeader
from ultra.Common_Ultra.UFL_Audit import IfData_TI


def processDMIF025_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name


    debug(f\"[{methodNm}] start......\")
    # 변수 초기화
    startDttm = \"\"; yyyyMM=\"\"
    piDate = \"\"; piTime = \"\"; errMsg = None;
    piStat = \"S\"

    # default response UDR 
    response = setCreateResponse()

    ifData = createIFData(wflNm, instanceNm, piCode)
    
    # default 응답전문 생성
    ifRtn = setCreateResult(piCode)

    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    yyyyMM = startDttm[:6] # yyyyMM
    piDate = startDttm[:8] # yyyyMMdd
    piTime = startDttm[8:14] #hhmmss

    werks = None 
    plnDtFrom = None
    plnDtTo = None
    poidList = None 
    body = None 
    totalRows = 0

    # 요청Data 분석
    obj = req.openAPIUDR
    # werks item 가져오기
    werksObj = getattr(obj, 'PlantInfoSet', ReqProdOrderHeader()) if hasattr(obj, 'PlantInfoSet') else None
    if werksObj is not None:
        werks = werksObj.Werks
    debug(f\"[{methodNm}] PlantInfoSet : {werks}\")

    # 필수 컬럼 정합성 비교
    if werks is None:
        errMsg = f\"[{methodNm}] must to set werks.\"
    else:
        # searchType item 가져오기
        searchType = getattr(obj, 'SearchType', ReqProdOrderHeader()) if hasattr(obj, 'SearchType') else None
        #debug(f\"[{methodNm}] searchType : {searchType}\")

        if searchType == \"2\":
            # plan dt item 가져오기
            plnDt = getattr(obj, 'PlndtInfoSet', ReqProdOrderHeader()) if hasattr(obj, 'PlndtInfoSet') else None
            #debug(f\"[{methodNm}] PlndtInfoSet : {plnDt}\")

            if plnDt is not None:
                # plan dt 시작일자, 종료일자 가져오기
                plnDtFrom = plnDt[0].PlndtFrom
                plnDtTo = plnDt[0].PlndtTo
            else:
                errMsg = f\"[{methodNm}] must to set Plan date range(from/to) to use search type with 2.\"
        elif searchType != \"1\":
            errMsg = f\"[{methodNm}] unknown search type {searchType}. can set with 1 or 2 only.\"
        
    if errMsg is not None:
        piStat = \"E\"
    else:
        conMes = None
        curMes = None
        
        try:
            # JDBC 연결 문자열 가져오기
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            conMes = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            
            curMes = conMes.cursor()
            debug(f\"[{methodNm}] MES DB Connection SUCCESS\")

            # 전송 가능 여부 판별(S or F)
            curMes.execute(
                SQL_DMIF025_FUNC, (plnDtFrom, plnDtTo)
            )
            conMes.commit()

            result = curMes.fetchone()[0]
            debug(f\"function result = {result}\")

            if result == \"F\":
                piStat = \"E\"
                errMsg = f\"[{methodNm}] the result of function call is {result}\"
            else :
                debug(f\"[{methodNm}] Search Type {searchType} 조회\")
                if searchType == \"1\":
                    curMes.execute(SQL_DMIF025_SEARCH_TYPE_1_SEL, (werks,))
                else:
                    debug(f\"[{methodNm}] plan date 조회\")
                    debug(f\"[{methodNm}] Plndt From : {plnDtFrom}\")
                    debug(f\"[{methodNm}] Plndt To : {plnDtTo}\")
                    curMes.execute(SQL_DMIF025_SEARCH_TYPE_2_SEL, ( werks, plnDtFrom, plnDtTo))
    
                # 조건에 부합하는 데이터 가져오기
                rows = curMes.fetchall()
    
                if not rows:
                    piStat = \"E\"
                    errMsg = \"No data found.\"
                else:
                    # 2. JSON 응답 규격에 맞게 Key 명칭 변경 (PascalCase 매핑)
                    prodOrdHead = []
                    
                    for r in rows:
                        prodOrdHead.append({
                              \"Poid\"        : r[0]
                            , \"Werks\"       : r[1]
                            , \"Menge\"       : float(r[2])
                            , \"YeildQty\"    : float(r[3])
                            , \"Meins\"       : r[4]
                            , \"OrderStatus\" : r[5]
                            , \"Matnr\"       : r[6]
                            , \"CreateDate\"  : r[7]
                            , \"CreateTime\"  : r[8]
                            , \"CreateUser\"  : r[9]
                        })
    
                    #debug(f\"result => {prodOrdHead}\")
    
                    # 4. 지정된 JSON 형식으로 반환
                    body = {\"ProdOrderHeader\" : prodOrdHead}
                    response.statusCode = 200
                    response.body = json.dumps(body)
                    #debug(f\"response => {response.body}\")
                    ifData.resultCode = piStat
                    ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(rows))} 건 처리\"
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] Error: \" + str(e)
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
                
        finally: 
            if curMes is not None: 
                debug(f\"[{methodNm}] Closing MES cursor...\")
                curMes.close()
            if conMes is not None: 
                debug(f\"[{methodNm}] Closing MES connection...\")
                conMes.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")


    if piStat == \"E\":
        response.statusCode = 500
        ifData.resultCode = piStat
        ifData.resultMsg = errMsg
        ifRtn.rtnMsg = errMsg
        body = {\"resMsg\": errMsg}
        response.body = json.dumps(body)
        debug(errMsg)

    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] saveIfLog 결과: \" + str(rtn) + \" | traceID: \" + str(ifData.traceID))
    debug(f\"[{methodNm}] END | instanceNm: \" + instanceNm + \" | 최종 상태: \" + piStat)
    
    req.response = response
    return req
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