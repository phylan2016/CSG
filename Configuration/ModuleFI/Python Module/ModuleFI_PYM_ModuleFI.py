{
  "Key": "DR1757636635330",
  "Name": "PYM_ModuleFI",
  "Type": "Python Module",
  "Version": 2,
  "Folder": "ModuleFI",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "
import sys
import oracledb

# 1. cx_Oracle 모듈 이름을 oracledb로 강제 매핑 (하위 호환성 확보)
# 이 작업은 다른 모듈들을 import 하기 전에 가장 먼저 수행되어야 합니다.
sys.modules[\"cx_Oracle\"] = oracledb

# 2. 이제 코드는 cx_Oracle을 불러온다고 생각하지만, 실제로는 oracledb가 작동합니다.
import cx_Oracle
import time

# 3. 기존 APL 모듈 임포트
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleFI_APL.APL_SQL_Functions import *

def procFI(wflNm, instanceNm, ifStartDt, input):
    
    # 변수 초기화
    trgtDB = \"\"; tblNm = \"PS_ZZ_PAYROLL_ERP_IF\"; 
    updateSDt = \"\"; updateEDt = \"\"; 
    errCode = \"\"; errMsg = \"\";
    reqCnt = 0; succCnt = 0; errCnt = 0; updateCnt = 0;
    objectNm = \"\"; objectSeq = 0; procDoneDt = \"\";
    
    # default 응답전문 생성
    picode == \"FI00260\"
    pistat = \"S\"
    
    # 응답 초기화
    input.response = {}
    input.response['dr-message'] = \"Success\"
    input.response['statusCode'] = 200
    
    # d.Target 배열 처리
    if hasattr(input, 'd') and hasattr(input.d, 'Target') and input.d.Target is not None:
        targetList = input.d.Target
        reqCnt = len(targetList)
        debug(\"(FI00260) 처리 대상: \" + str(reqCnt) + \"건\")
        
        if reqCnt == 0:
            input.response['dr-message'] = \"Failure: No dax`ta to process\"
            input.response['statusCode'] = 400
            return input
        
        # DB별로 그룹핑
        dbGroups = {}
        validationErrors = 0
        
        for i, target in enumerate(targetList):
            # UDR 필드 접근 (대소문자 주의)
            bukrs = getattr(target, 'Bukrs', None)
            belnr = getattr(target, 'Belnr', None)
            gjahr = getattr(target, 'Gjahr', None) 
            month = getattr(target, 'Month', None)
            gsber = getattr(target, 'Gsber', None)
            closingStatus = getattr(target, 'Closing_Status', None)
            runType = getattr(target, 'Run_Type', None)
            subRunType = getattr(target, 'Sub_Run_Type', None)
            seq = getattr(target, 'Seq', None)
            
            # 필수값 체크
            if not bukrs or not gjahr or not month or not belnr:
                debug(\"(FI00260) 항목[\" + str(i+1) + \"] 필수값 누락 - BUKRS:\" + str(bukrs) + 
                      \", GJAHR:\" + str(gjahr) + \", MONTH:\" + str(month) + \", BELNR:\" + str(belnr))
                validationErrors += 1
                continue
            
            # DB 결정
            if len(bukrs) >= 4:
                system = \"HUBIC\"
                factory = bukrs[0:4]
                database = getDbInfo(system, factory)
                
                if not database:
                    debug(\"(FI00260) Database not found for BUKRS: \" + bukrs)
                    validationErrors += 1
                    continue
                
                # DB별 그룹에 추가
                if database not in dbGroups:
                    dbGroups[database] = []
                
                # GSBER 파라미터 처리
                gsberParam = None if bukrs not in [\"C400\", \"C410\"] else gsber
                
                dbGroups[database].append({
                    'BELNR': belnr,
                    'BUKRS': bukrs,
                    'GSBER': gsberParam,
                    'GJAHR': gjahr,
                    'MONTH': month,
                    'CLOSING_STATUS': closingStatus,
                    'RUN_TYPE': runType,
                    'SUB_RUN_TYPE': subRunType,
                    'SEQ': seq,
                    'INDEX': i + 1  # 디버깅용 인덱스
                })
        
        # 검증 실패만 있는 경우
        if len(dbGroups) == 0:
            input.response['dr-message'] = \"Failure: All \" + str(reqCnt) + \" items failed validation\"
            input.response['statusCode'] = 400
            errCnt = reqCnt
            debug(\"(FI00260) 모든 항목 검증 실패\")
            return input
        
        # DB별 트랜잭션 처리
        totalDbErrors = 0
        dbErrorMap = {}  # unique 에러 추적
        
        for database, dataList in dbGroups.items():
            debug(\"(FI00260) DB: \" + database + \", 처리 건수: \" + str(len(dataList)))
            batchSuccess = False
            batchUpdateCnt = 0
            
            try:
                # Database 연결
                conn = cx_Oracle.connect(getConnectionString(database))
                debug(\"(FI00260) Database connected: \" + database)
                cursor = conn.cursor()
                
                # 트랜잭션 시작
                updateSDt = time.strftime(\"%Y%m%d%H%M%S\")
                
                try:
                    # 배치 UPDATE 실행
                    for item in dataList:
                        sql = \"\"\"
                            UPDATE PS_ZZ_PAYROLL_ERP_IF
                            SET BELNR = :1,
                                UPDATE_DATE = SYSDATE,
                                UPDATE_USER = 'MZ_FI00260'
                            WHERE BUKRS = :2
                              AND NVL(GSBER, ' ') = NVL(:3, ' ')
                              AND GJAHR = :4
                              AND MONTH = :5
                              AND NVL(CLOSING_STATUS, ' ') = NVL(:6, ' ')
                              AND NVL(RUN_TYPE, ' ') = NVL(:7, ' ')
                              AND NVL(SUB_RUN_TYPE, ' ') = NVL(:8, ' ')
                        \"\"\"
                        
                        cursor.execute(sql, (
                            item['BELNR'],
                            item['BUKRS'],
                            item['GSBER'] if item['GSBER'] else ' ',
                            item['GJAHR'],
                            item['MONTH'],
                            item['CLOSING_STATUS'] if item['CLOSING_STATUS'] else ' ',
                            item['RUN_TYPE'] if item['RUN_TYPE'] else ' ',
                            item['SUB_RUN_TYPE'] if item['SUB_RUN_TYPE'] else ' '
                        ))
                        
                        rowcount = cursor.rowcount
                        if rowcount > 0:
                            batchUpdateCnt += rowcount
                            debug(\"(FI00260) 항목[\" + str(item['INDEX']) + \"] Success: \" + 
                                  str(rowcount) + \" rows updated for BELNR=\" + item['BELNR'])
                        else:
                            debug(\"(FI00260) 항목[\" + str(item['INDEX']) + \"] No data to update for BELNR=\" + item['BELNR'])
                    
                    # 모든 UPDATE 성공 시 COMMIT
                    conn.commit()
                    succCnt += len(dataList)
                    updateCnt += batchUpdateCnt
                    batchSuccess = True
                    debug(\"(FI00260) Batch COMMIT - DB: \" + database + \", Updated rows: \" + str(batchUpdateCnt))
                    
                except cx_Oracle.DatabaseError as e:
                    # 에러 발생 시 ROLLBACK
                    conn.rollback()
                    errCnt += len(dataList)
                    totalDbErrors += len(dataList)
                    
                    errCode = str(e.args[0].code) if hasattr(e.args[0], 'code') else '-1'
                    errMsg = str(e)
                    
                    # unique 에러 기록
                    errorKey = \"DB_ERROR_\" + errCode
                    if errorKey not in dbErrorMap:
                        dbErrorMap[errorKey] = True
                        debug(\"(FI00260) Database Error [\" + errCode + \"]: \" + errMsg)
                    
                    debug(\"(FI00260) Batch ROLLBACK - DB: \" + database)
                    
                updateEDt = time.strftime(\"%Y%m%d%H%M%S\")
                
            except Exception as e:
                # 연결 실패
                errCnt += len(dataList)
                totalDbErrors += len(dataList)
                
                errorKey = \"DB_CONNECTION_ERROR_\" + database
                if errorKey not in dbErrorMap:
                    dbErrorMap[errorKey] = True
                    debug(\"(FI00260) Connection error for \" + database + \": \" + str(e))
                
            finally:
                # 연결 종료
                if 'cursor' in locals():
                    cursor.close()
                if 'conn' in locals():
                    conn.close()
                    
            procDoneDt = time.strftime(\"%Y%m%d%H%M%S\")
            
            # Audit 저장
            if 'updateSDt' in locals():
                auditInsert(wflNm, instanceNm, ifStartDt, picode, \"MZ-FI\", database,
                           tblNm, \"\", updateSDt, updateEDt, procDoneDt, \"\", \"\",
                           \"S\" if batchSuccess else \"F\", errMsg if not batchSuccess else \"\",
                           len(dataList), batchUpdateCnt if batchSuccess else 0,
                           len(dataList) if not batchSuccess else 0, 0, 0)
        
        # 최종 결과 처리
        errCnt += validationErrors  # 검증 실패 건수 추가
        totalProcessed = succCnt + errCnt
        
        if errCnt == 0:
            input.response['statusCode'] = 200
            input.response['dr-message'] = \"Success: Input \" + str(reqCnt) + \", Success \" + str(succCnt) + \", Failed 0\"
        elif succCnt > 0:
            input.response['statusCode'] = 207  # Multi-Status
            input.response['dr-message'] = \"Partial: Input \" + str(reqCnt) + \", Success \" + str(succCnt) + \", Failed \" + str(errCnt)
        else:
            input.response['statusCode'] = 500
            input.response['dr-message'] = \"Failure: Input \" + str(reqCnt) + \", Success 0, Failed \" + str(errCnt)
    
    else:
        input.response['dr-message'] = \"Failure: No data to process\"
        input.response['statusCode'] = 400
        
    debug(\"(FI00260) 처리 완료 - Total: \" + str(reqCnt) + \", Success: \" + str(succCnt) + \", Error: \" + str(errCnt))
    
    return input",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "cx_Oracle을 oracledb로 전환"
}