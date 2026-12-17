{
  "Key": "DR1757652925332",
  "Name": "PYM_FI00260",
  "Type": "Python Module",
  "Version": 27,
  "Folder": "ModuleFI_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import oracledb as cx_Oracle
import time
import inspect
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import json


from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleFI_APL.APL_SQL_Functions import *
from apl.Database_APL.APL_DBConn_Custom import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from datetime import datetime

def procFI00260_Python(wflNm, instanceNm, piCode, req):
    methodNm = inspect.currentframe().f_code.co_name
    
    debug(f\"[{methodNm}] start......\")
    # 변수 초기화
    trgtDB = \"\"; tblNm = \"\"; sql = \"\"; rtnMsg = \"\";
    startDttm = \"\"; updateSDt = \"\"; updateEDt = \"\"; 
    ifNo = \"\"; piDate = \"\"; piTime = \"\"; piStat=\"S\"; errCode = \"\"; errMsg = \"\";
    reqCnt = 0; succCnt = 0; errCnt = 0;
    objectNm = \"\"; objectSeq = 0; yyyyMM=\"\"; dataStartDt = \"\"; dataEndDt = \"\"; procDoneDt = \"\";
    
    \"\"\"
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData = IfData_TI()    
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode     = piCode
    ifData.baseYM     = reqDttm[:6]
    ifData.reqTime    = reqDttm
    ifData.resultCode = piStat
    ifData.resultMsg  = \"SUCCESS\"       
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    # default 응답전문 생성
    ifRtn = setCreateResult(piCode)
    \"\"\"
    ifRtn = setCreateResult()
    ifRtn.piCode = piCode
    ifRtn.rtnCd = \"S\"
    ifRtn.rtnMsg = \"Success\"
    \"\"\"
    
    startDttm = time.strftime(\"%Y%m%d%H%M%S\")
    yyyyMM = startDttm[:6] # yyyyMM
    piDate = startDttm[:8] # yyyyMMdd
    piTime = startDttm[8:14] #hhmmss
    
    # 요청Data 분석
    debug(f\"[{methodNm}] openAPIUDR ==> \"+ str(req.openAPIUDR.d.TargetData) + \", udrLength : \" + str(len(req.openAPIUDR.d.TargetData)))
    if(req.openAPIUDR.d.TargetData != None and len(req.openAPIUDR.d.TargetData) > 0):
        # 대상 Database 선택
        #trgtSystem = getDbInfo(CONST_HUBIC, req.openAPIUDR.d.TargetData[0].Bukrs)
        trgtSystem = getDbProfile(CONST_HUBIC, req.openAPIUDR.d.TargetData[0].Bukrs, piCode)
        debug(f\"[{methodNm}] 대상 Database : \" + str(trgtDB) + \",  인입 BUKRS : \" + str(req.openAPIUDR.d.TargetData[0].Bukrs))
        tblNm = \"PS_ZZ_PAYROLL_ERP_IF\"
        sql = SQL_FI00260_PYM
        
        dataStartDt = time.strftime(\"%Y%m%d%H%M%S\")
        targetLst = [] # Bulk Insert를 위한 인입데이터 저장용 list 변수 선언
        dataSeq = 0
        reqCnt = len(req.openAPIUDR.d.TargetData)
        
        # Bulk Insert를 위한 인입데이터를 List 변수에 저장
        while dataSeq < reqCnt:
            targetLst.append((
                req.openAPIUDR.d.TargetData[dataSeq].Belnr,                
                piCode, piStat, piDate, piTime,
                req.openAPIUDR.d.TargetData[dataSeq].Bukrs,
                req.openAPIUDR.d.TargetData[dataSeq].Gsber,
                req.openAPIUDR.d.TargetData[dataSeq].Gjahr,
                req.openAPIUDR.d.TargetData[dataSeq].Month,
                req.openAPIUDR.d.TargetData[dataSeq].ClosingStatus,
                req.openAPIUDR.d.TargetData[dataSeq].RunType,
                req.openAPIUDR.d.TargetData[dataSeq].SubRunType,
                req.openAPIUDR.d.TargetData[dataSeq].Seq))
            
            dataSeq += 1
        
        debug(f\"[{methodNm}] 처리대상 건수 : \" + str(len(targetLst)))


        # DB 처리
        conn = None
        cursor = None
        try:
            trgtSystem = trgtSystem.split(\"_\")[3] # Database_Profile.DB_HUBIC_HQ
            objectNm = \"Database\"
            objectSeq = 0
            
            # Database 연결
            #conn = cx_Oracle.connect(getJdbcConnectionString(CONST_HUBIC, req.openAPIUDR.d.TargetData[0].Bukrs))
            #database = getJdbcConnStr(CONST_HUBIC, req.openAPIUDR.d.TargetData[0].Bukrs, piCode)
            #conn = cx_Oracle.connect(database)
            #conn = cx_Oracle.connect(\"HUBICIF/HUBICIF@211.54.128.21:1521/HUBICVJ\") (운영 정보)
            #comm = cx_Oracle.connect(\"HUBICIF/HUBICIF@172.30.10.21:1521/HBTEST\") (개발 정보)
            # Bukrs 값 중에서 신규 값들의 범위는 {'C200', 'C210'} 등으로 되어 있는 값들을 대상으로 테스트 진행 가능 (개발)
            dbconn = py_custom.getJDBCThickMode(CONST_HUBIC, req.openAPIUDR.d.TargetData[0].Bukrs, piCode)

            debug(f\"[{methodNm}] JDBC String: \" + str(dbconn))
        
            libpath = getOracleThickLibPath()
    #        debug(f\"[{methodNm}] libpath)
            cx_Oracle.init_oracle_client(lib_dir=libpath)
            conn = cx_Oracle.connect(
                user=dbconn[0],
                password=dbconn[1],
                dsn=dbconn[2]
            )
            
            cursor = conn.cursor()
            debug(f\"[{methodNm}] \" + trgtSystem + \" Database connected...\")
            
            # Bulk Insert 실행
            objectSeq = 1
            objectNm = tblNm
            cursor.prepare(sql)
            cursor.executemany(sql, targetLst)
            succCnt = cursor.rowcount
            dataEndDt = time.strftime(\"%Y%m%d%H%M%S\")
            debug(f\"[{methodNm}] \" + str(succCnt) + \"Data try update..........\")
        except cx_Oracle.DatabaseError as e:
            piStat = \"E\"
            errMsg = f\"[{methodNm}] Database Error !! \" + str(e)
            #ifData.resultCode = piStat
            #ifData.errorMsg = errMsg
            #debug(errMsg)
            
            #ifRtn.rtnCd = piStat
            #errCode, errMsg = e.args[0].message[:].split(': ')
            #errMsg = str(e)
            #ifRtn.rtnMsg =  str(errCode) + \", \" + errMsg
        finally: 
            if piStat == \"E\" :
                if(conn != None): 
                    conn.rollback()
                    debug(f\"[{methodNm}] rolback!!!\")
                errCnt = reqCnt
            else:
                if(conn != None): 
                    conn.commit()
                debug(f\"[{methodNm}] \" + \"Data Update 성공. Update rows : \" + str(succCnt))

            # Target System 연결 종료 
            if(cursor != None): 
                cursor.close()
            if(conn != None): 
                conn.close()
            
        procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")
        
    else:
        piStat = \"E\"
        #ifRtn.rtnCd = piStat
        errMsg = f\"[{methodNm}] input data is empty.\"
        saveIFErrLog(wflNm, instanceNm, piCode, piStat, errMsg)

#    resp.body = str(ifRtn.rtnMsg)

    if piStat == \"E\":
        ifData.resultCode = piStat
        ifData.errorMsg = errMsg
        debug(errMsg)
        ifRtn.rtnMsg = errMsg
    # 오류 발생 시 알말 메일 발송은 PYM_ModuleFI에서 처리함.
    else:
        rtn = saveIfLog(ifData)    

    # 응답데이터 셋팅
    resp = setCreateResponse()    

    resp.statusCode = 500 if piStat == \"E\" else 200

    resp.headers = {
        \"Content-Type\": [\"application/json\"],
        \"DR-message\": [str(ifRtn.rtnMsg)]
    }

    debug(f\"[{methodNm}] 응답 메시지: \" + str(resp));
    
    req.response = resp
    
    return req
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from C:\\zz_Install\\Source\\ModuleFA_FI00260_Modify_20261106.zip"
}