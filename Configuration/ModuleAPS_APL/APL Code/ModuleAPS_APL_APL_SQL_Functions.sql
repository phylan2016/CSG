{
  "Key": "DR1760946043358",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 33,
  "Folder": "ModuleAPS_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "
// ==================== APS-IF021 반제품 이동계획 전송 ====================
final string SQL_APSIF021_SEL = 
    \" SELECT aps_version_id as apsvid, serial_no as zseq, matnr as matnr, fga_style as zz_style, fga_size as groes, \" +
    \"        from_plant as reswk, from_workcenter as farbpl, from_line as fline, to_plant as werks, to_workcenter as tarbpl, \" +
    \"        to_line as tline, TO_CHAR(plan_date::DATE, 'YYYY-MM-DD') as badat, TO_CHAR(plan_time::TIME, 'HH24:MI:SS') as uzeit, car_seq as seqnc, qty as menge, uom as meins, \" +
    \"        nike_po_no as ebeln, nike_po_seq as ebelp, TO_CHAR(fga_date::DATE, 'YYYY-MM-DD') as zfgadt, fga_plant as zfgaplant, fga_line as fgaline\" +
    \"   FROM csg.dro_mm_transfer_plan \" +
    \"  WHERE pistat  = ? \";

final string SQL_APSIF021_UP = 
    \" UPDATE csg.dro_mm_transfer_plan \" + 
    \"    SET picode = ?, \" + 
    \"        pistat = ?, \" + 
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" + 
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" + 
    \"  WHERE pistat = ? \";

// ==================== EP-IF010 GMP 4개월 생산계획 전송 ====================
final string SQL_EPIF010_SEL = 
    \" SELECT if_date as Zerdat, if_seq_no as Zseq, plant as Werks, work_center as Arbpl,  \" +
    \"        function_location_line as ZfunclocLine, plan_start_date as ZplanStartDate, \" +
    \"        vendor_code as Partner, material_code as Matnr, material_type as Mtart, qty as Menge, uom as Meins, \" +
    \"        pistat as Pistat\" +
    \"   FROM csg.dro_co_mp_result \" +
    \"  WHERE pistat = %s \" + 
    \"  LIMIT %s \";

final string SQL_EPIF010_UP = 
    \" UPDATE csg.dro_co_mp_result \" + 
    \"    SET picode = %s, \" + 
    \"        pistat = %s, \" + 
    \"        pidate = %s, \" + 
    \"        pitime = %s \" + 
    \"  WHERE (if_date, if_seq_no, plant, work_center, function_location_line, \" +
    \"         plan_start_date, vendor_code, material_code) in ( %s ) \" ;

// ==================== APS-IF 연속 생산 PO ====================
final string SQL_APSIF_PlanHead_SEL = 
    \" SELECT poid, podt, poseq, ptype, werks, lgort, auart, zgubn,  \" +
    \"        matnr, psttr, pedtr, gsuzs, gluzs, menge, meins, arbpl \" +
    \"   FROM csg.dro_pp_fp_order_header \" +
   \"  WHERE pistat = ? \";

final string SQL_APSIF_PlanDtl_SEL = 
    \" SELECT poid, dyseq as apsid, plndt, pseqe, matnr, mcs, color, psttr,  \" +
    \"        pedtr, zdseq, menge, meins, arbpl, line, zch04, zmold \" +
    \"   FROM csg.dro_pp_fp_order_detail \" +
    \"  WHERE pistat = ? \" ;

final string SQL_APSIF_PegInfo_SEL = 
    \" SELECT pg.poid, pg.dyseq as apsid, pg.plndt, pg.pseqe, pg.zdpeg, pg.menge, pg.meins \" +
    \"   FROM csg.dro_pp_fp_order_detail dt  \" +
    \"  INNER JOIN csg.dro_pp_fp_order_peg pg  \" +
    \"     ON dt.poid = pg.poid AND dt.dyseq  = pg.dyseq  \" +
    \"  WHERE dt.pistat = ? \" ;

final string SQL_APSIF_PrtInfo_SEL = 
    \" SELECT pt.poid, pt.dyseq as apsid, pt.plndt, pt.pseqe, pt.usr00,  \" +
    \"        pt.psnfh, pt.patnr, pt.equnr, pt.ctime, pt.pim, pt.meins \" +
    \"   FROM csg.dro_pp_fp_order_detail dt  \" +
    \"  INNER JOIN csg.dro_pp_fp_order_prt pt \" +
    \"     ON dt.poid = pt.poid AND dt.dyseq  = pt.dyseq  \" +
    \"  WHERE dt.pistat = ? \" ;
    
final string SQL_APSIF_DemInfo_SEL = 
    \" SELECT de.poid, de.dyseq as apsid, de.plndt, de.pseqe, de.ebeln, de.ebelp, de.auart, de.augru,  \" +
    \"        de.ogac, de.gac, de.style, de.zsize_t, de.fwerk, de.fline, de.fdate, de.full_yn \" +
    \"   FROM csg.dro_pp_fp_order_detail dt  \" +
    \"  INNER JOIN csg.dro_pp_fp_order_demand de \" +
    \"     ON dt.poid = de.poid AND dt.dyseq  = de.dyseq  \" +
    \"  WHERE dt.pistat = ? \" ;

final string SQL_APSIF_PlanHead_UP = 
    \" UPDATE csg.dro_pp_fp_order_header \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat = ? \" ;

final string SQL_APSIF_PlanDtl_UP = 
    \" UPDATE csg.dro_pp_fp_order_detail \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat  = ? \" ;
    
// ==================== APS-IF 연속 생산 PO (한줄처리) ====================

// Header 조회 (배치 단위)
final string SQL_APSIF_PlanHead_SEL_ListAgg = 
    \" SELECT poid, podt, poseq, ptype, werks, lgort, auart,  \" +
    \"        matnr, psttr, pedtr, gsuzs, gluzs, menge, meins, arbpl, \" +
    \"        stlal, xmnga, ext01, ext02, ext03 \" +
    \"   FROM csg.dro_pp_fp_ord_header \" +
    \"  WHERE pistat IN (?, ?) \" +
    \"    AND poid > ? \" +
    \"  ORDER BY poid ASC \" +
    \"  LIMIT ? \";

// Detail 조회 (pistat='P')
final string SQL_APSIF_PlanDtl_SEL_PreFetch = 
    \" SELECT MIN(POID) AS FirstPoid, MAX(POID) AS LastPoid \" +
    \" FROM ( \" +
    \"     SELECT poid, dyseq as apsid, plndt, pseqe, matnr, mcs, color, psttr,  \" +
    \"            pedtr, zdseq, menge, meins, arbpl, line, zch04, zmold, bstmi \" +
    \"       FROM csg.dro_pp_fp_ord_detail \" +
    \"      WHERE pistat IN (?, ?)  \" +
    \"        AND poid > ? \" +
    \"      ORDER BY poid ASC \" +
    \"      LIMIT ? \" + 
    \" )\";

// Detail 조회 (pistat='P')
final string SQL_APSIF_PlanDtl_SEL_ListAgg = 
    \" SELECT poid, dyseq as apsid, plndt, pseqe, matnr, mcs, color, psttr,  \" +
    \"        pedtr, zdseq, menge, meins, arbpl, line, zch04, zmold, bstmi \" +
    \"   FROM csg.dro_pp_fp_ord_detail \" +
    \"  WHERE pistat IN (?, ?)  \" +
    \"    AND poid between ? and ? \" +
    \"  ORDER BY poid ASC \" ;



// PegInfo 조회
final string SQL_APSIF_PegInfo_SEL_ListAgg = 
    \" select p.poid, p.dyseq as apsid, p.plndt, p.pseqe \" + 
    \"      , string_agg( \" + 
    \"            CASE  \" + 
    \"                WHEN p.vendor_code IS NOT NULL AND p.vendor_code <> ''  \" + 
    \"                THEN p.vendor_code  \" + 
    \"                ELSE p.zdpeg  \" + 
    \"            END\" + 
    \"        , '|' ORDER BY p.zdpeg) AS zdpeg_group \" + 
    \"      , string_agg(coalesce(p.menge::text, ''), '|' ORDER BY (zdpeg = 'Default'), zdpeg) AS menge_group \" + 
    \"      , max(p.meins) as meins \" + 
    \"      , string_agg(coalesce(p.peg_default_werks, ''), '|' ORDER BY p.zdpeg) AS peg_default_werks_group \" + 
    \"      , string_agg(coalesce(p.peg_default_arbpl, ''), '|' ORDER BY p.zdpeg) AS peg_default_arbpl_group \" + 
    \"      , (case when max(vendor_code) is null then  'N' else 'Y' end) as vendor_yn \" +     
    \" from csg.dro_pp_fp_ord_peg p  \" + 
    \"  where exists ( \" + 
    \"  \t\tselect 1  \" + 
    \"  \t\t  from csg.dro_pp_fp_ord_detail d  \" + 
    \"  \t\t where d.poid = p.poid and d.dyseq = p.dyseq and d.plndt = p.plndt and d.pseqe = p.pseqe \" + 
    \"  \t\t   and d.pistat IN (?, ?) \" + 
    \"          and d.poid >= ? \" +
    \"          and d.poid <= ? \" +
    \"  \t\t) \" + 
    \" group by p.poid, p.dyseq, p.plndt, p.pseqe \";


// PrtInfo 조회
final string SQL_APSIF_PrtInfo_SEL_ListAgg = 
    \" select poid, dyseq as apsid, plndt, pseqe, usr00, psnfh, patnr, equnr, ctime, pim, meins \" + 
    \" from csg.dro_pp_fp_ord_prt p \" + 
    \" where exists ( \" + 
    \"  \t\tselect 1  \" + 
    \"  \t\t  from csg.dro_pp_fp_ord_detail d  \" + 
    \"  \t\t where d.poid = p.poid and d.dyseq = p.dyseq and d.plndt = p.plndt and d.pseqe = p.pseqe \" + 
    \"  \t\t   and d.pistat IN (?, ?) \" + 
    \"          and d.poid >= ? \" +
    \"          and d.poid <= ? \" +
    \"  \t\t) \";


// DemInfo 조회 
final string SQL_APSIF_DemInfo_SEL_ListAgg = 
    \" select de.poid, de.dyseq as apsid, de.plndt, de.pseqe, de.ebeln, de.ebelp, de.auart, de.augru, de.ogac, de.gac, \" + 
    \" de.style_cd as style, de.zsize_t, de.fwerk, de.fline, de.fdate, de.full_yn, de.farbpl \" + 
    \" from csg.dro_pp_fp_ord_demand de \" + 
    \" where exists ( \" + 
    \"  \t\tselect 1  \" + 
    \"  \t\t  from csg.dro_pp_fp_ord_detail d  \" + 
    \"  \t\t where d.poid = de.poid and d.dyseq = de.dyseq and d.plndt = de.plndt and d.pseqe = de.pseqe \" + 
    \"  \t\t   and d.pistat IN (?, ?) \" + 
    \"          and d.poid >= ? \" +
    \"          and d.poid <= ? \" +
    \"  \t\t)\";

    
// Header 상태 업데이트 (R → P)
final string SQL_APSIF_PlanHead_UP_ListAgg = 
    \" UPDATE csg.dro_pp_fp_ord_header \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat IN (?, ?) \" +
    \"    AND poid >= ? \" +
    \"    AND poid <= ? \";

// Detail 상태 업데이트 (R → P)
final string SQL_APSIF_PlanDtl_UP_ListAgg = 
    \" UPDATE csg.dro_pp_fp_ord_detail \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat IN (?, ?) \" +
    \"    AND poid >= ? \" +
    \"    AND poid <= ? \";
    
// Header 상태 업데이트 (P → R,S)
final string SQL_APSIF_PlanHead_UP_ListAgg_Res = 
    \" UPDATE csg.dro_pp_fp_ord_header \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat = ? \" +
    \"    AND poid >= ? \" +
    \"    AND poid <= ? \";

// Detail 상태 업데이트 (P → R,S)
final string SQL_APSIF_PlanDtl_UP_ListAgg_Res = 
    \" UPDATE csg.dro_pp_fp_ord_detail \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat = ? \" +
    \"    AND poid >= ? \" +
    \"    AND poid <= ? \";

// ==================== APS-IF 연속 생산 PO (DM Insert) ====================
final string SQL_APSIF_PlanHead_INS = 
    \" INSERT INTO apsplan.dmif_fp_order_header  \" +
    \" \t     ( poid, podt, poseq, ptype, werks,  \" +
    \" \t\t   lgort, auart, zgubn, matnr, psttr,  \" +
    \" \t\t   pedtr, gsuzs, gluzs, menge, meins,  \" +
    \" \t\t   arbpl, picode, pistat, pidate, pitime ) \" +
    \" VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
    \" \t\t   ?, ?, ?, ?, ?, ?, ?, ?, ?, ? ) \";

final string SQL_APSIF_PlanDtl_INS = 
    \" INSERT INTO apsplan.dmif_fp_order_detail  \" +
    \" \t     ( poid, dyseq, plndt, pseqe, matnr,  \" +
    \" \t   \t   mcs, color, psttr, pedtr, zdseq,  \" +
    \" \t   \t   menge, meins, arbpl, line, zch04,  \" +
    \" \t   \t   zmold, picode, pistat, pidate, pitime ) \" +
    \" VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
    \" \t\t   ?, ?, ?, ?, ?, ?, ?, ?, ?, ? ) \";
      
final string SQL_APSIF_PegInfo_INS =  
    \" INSERT INTO apsplan.dmif_fp_order_peg  \" +
    \" \t     ( poid, dyseq, plndt, pseqe, zdpeg,  \" +
    \"          menge, meins, picode, pistat, pidate,  \" +
    \" \t\t   pitime ) \" +
    \" VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
    \" \t\t   ? ) \";
    
final string SQL_APSIF_PrtInfo_INS =  
    \" INSERT INTO apsplan.dmif_fp_order_prt  \" +
    \" \t     ( poid, dyseq, plndt, pseqe, usr00,  \" +
    \" \t\t   psnfh, patnr, equnr, ctime, pim,  \" +
    \" \t\t   meins, picode, pistat, pidate, pitime ) \" +
    \" VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
    \" \t\t   ?, ?, ?, ?, ? ) \";

final string SQL_APSIF_DemInfo_INS =  
    \" INSERT INTO apsplan.dmif_fp_order_demand  \" +
    \" \t     ( poid, dyseq, plndt, pseqe, ebeln,  \" +
    \" \t\t   ebelp, auart, augru, ogac, gac,  \" +
    \" \t\t   style, zsize_t, fwerk, fline, fdate,  \" +
    \" \t\t   full_yn, picode, pistat, pidate, pitime ) \" +
    \" VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
    \" \t\t   ?, ?, ?, ?, ?, ?, ?, ?, ?, ? ) \";
    
// ==================== SD-I-170_get_FP_from_APS_ODATA 전송 ====================
final string SQL_SDI170_SEL = 
    \" SELECT werks, ebeln, ebelp, arbpl, fga_line, \" + 
    \"        aps_plan_date, start_date, end_date, matnr, qty, \" + 
    \"        meins \" + 
    \"   FROM csg.dro_sd_fga_fp_plan \" +
    \"  WHERE pistat = ? \";

final string SQL_SDI170_UP = 
    \" UPDATE csg.dro_sd_fga_fp_plan \" +
    \"    SET picode = ?, \" +
    \"        pistat = ?, \" +
    \"        pidate = TO_CHAR(now(), 'yyyymmdd'), \" +
    \"        pitime = TO_CHAR(now(), 'hh24miss') \" +
    \"  WHERE pistat = ? \";


// ======================= IF-APSIF043 [PLM-PM] Equipment Diapatch Request(설비 배치계획 및 배치실적) ==============
final string SQL_APSIF043_SEL = 
    \" SELECT CED._PLANT AS werks, CED._PLM_REQ_NUM AS plmnum, CER._SEQ_NUM AS seq_num,  \" +
    \" \t     CER._DUE_DATE AS due_date, CER._OPERATION AS operation, CER._SUB_OP AS sub_oper,  \" +
    \" \t     CER._PLANT_BD AS building, CER._LINE AS line, CER._WORKCENTER AS work_center,  \" +
    \" \t     CER._PRT AS submt, CER._REQ_QTY AS req_qty \" +
    \"   FROM innovator.CS_EQUPMENT_DISPATCH CED \" +
    \"  INNER JOIN innovator.CS_EQUPMENT_DISPATCH_TAIL CET \" +
    \"     ON CED.id = CET.SOURCE_ID \" +
    \"  INNER JOIN innovator.CS_EQUIP_DISPATCH_REQ CER \" +
    \"     ON CER.id = CET.RELATED_ID \" +
    \"  WHERE CER._IFC_FLAG != ? \";

// PLM) MS-SQL CS_EQUIP_DISPATCH_REQ 테이블 _IFC_FLAG, _IFC_DATE 업데이트
final string SQL_APSIF043_MS = 
    \" UPDATE innovator.CS_EQUIP_DISPATCH_REQ \" +
    \"    SET _IFC_FLAG = ?,  \" + 
    \" \t     _IFC_DATE = FORMAT(GETDATE(), 'yyyyMMdd') \" + 
    \"  WHERE _SEQ_NUM = ? \";

// APS) PostgreSQL 데이터 Insert_Update
final string SQL_APSIF043_POSTGRE = 
    \"INSERT INTO csg.dri_plm_equipment_dispatch_request \" + 
    \"       ( werks, plmnum, seq_num, due_date, operation,  \" +
    \"         sub_oper, building, line, work_center, submt, req_qty ) \" + 
    \"VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) \" +
    \"    ON CONFLICT (werks, plmnum, seq_num) \" +
    \"    DO UPDATE SET  \" +
    \"         due_date=EXCLUDED.due_date,  \" +
    \"         operation=EXCLUDED.operation,  \" +
    \"         sub_oper=EXCLUDED.sub_oper,  \" +
    \"         building=EXCLUDED.building,  \" +
    \"         line=EXCLUDED.line,  \" +
    \"         work_center=EXCLUDED.work_center,  \" +
    \"         submt=EXCLUDED.submt,  \" +
    \"         req_qty=EXCLUDED.req_qty  \";
    
// Work Center Calendar Form APS I/F
final string SQL_APSIF0046_APS_SENT_RSLT_SET= 
    \"update csg.dro_pp_wc_shift_calendar \" + 
    \" set pistat = %s \" + 
    \" where pistat in (%s, %s) \" + 
    \"   and date >= TO_CHAR(CURRENT_DATE, 'YYYYMMDD') and date <= TO_CHAR(CURRENT_DATE + INTERVAL '13 days', 'YYYYMMDD') \";

final string SQL_APSIF0046_APS_SEND_MARK= 
    \"update csg.dro_pp_wc_shift_calendar \" + 
    \" set pistat = ? \" + 
    \" where pistat = ? \" + 
    \"   and date >= TO_CHAR(CURRENT_DATE, 'YYYYMMDD') and date <= TO_CHAR(CURRENT_DATE + INTERVAL '13 days', 'YYYYMMDD') \";

// Work Center Calendar Form APS I/F
final string SQL_APSIF0046_APS_GET= 
    \"select plant_cd, if_date, if_seq, workcenter, date, shift, \" + 
    \"       shift_type, shift_holi_yn, shift_start_time, shift_end_time, shift_break_time_start, \" + 
    \"       shift_break_time_end \" + 
    \"  from csg.dro_pp_wc_shift_calendar \" + 
    \" where pistat = ? \" + 
    \"   and date >= TO_CHAR(CURRENT_DATE, 'YYYYMMDD') and date <= TO_CHAR(CURRENT_DATE + INTERVAL '13 days', 'YYYYMMDD') \";

// Work Center Calendar Form APS I/F
final string SQL_APSIF0046_APS_DM_GET= 
    \"select plant_cd, workcenter, date, shift, \" + 
    \"       shift_type, shift_holi_yn, shift_start_time, shift_end_time, shift_break_time_start, \" + 
    \"       shift_break_time_end \" + 
    \"  from csg.dro_pp_wc_shift_calendar \" + 
    \" where pistat in (%s, %s) \" + 
    \"   and date >= TO_CHAR(CURRENT_DATE, 'YYYYMMDD') and date <= TO_CHAR(CURRENT_DATE + INTERVAL '13 days', 'YYYYMMDD') \";


final string SQL_APSIF0046_DM_CLEAR = 
    \"DELETE FROM master.dmbs_workcenter_calendar \" + 
    \"where (plant_cd, date) IN ( %s ) \" +
    \"RETURNING 1 \";


final string SQL_APSIF0046_DM_SET = 
    \"INSERT INTO master.dmbs_workcenter_calendar \" + 
    \"     ( plant_cd, workcenter, date, shift, shift_type, \" + 
    \"       shift_holi_yn, shift_start_time, shift_end_time, shift_break_time_start, shift_break_time_end, \" + 
    \"       picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (plant_cd, workcenter, date, shift) \" + 
    \"DO UPDATE SET \" + 
    \"   shift_type=EXCLUDED.shift_type,                         shift_holi_yn=EXCLUDED.shift_holi_yn, \" + 
    \"   shift_start_time=EXCLUDED.shift_start_time,             shift_end_time=EXCLUDED.shift_end_time, \" + 
    \"   shift_break_time_start=EXCLUDED.shift_break_time_start, shift_break_time_end=EXCLUDED.shift_break_time_end, \" + 
    \"   update_date=EXCLUDED.update_date,                       update_time=EXCLUDED.update_time, \" + 
    \"   picode=EXCLUDED.picode,                                 pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate,                                 pitime=EXCLUDED.pitime \" +
    \"   RETURNING xmax = 0 \";


/* APS-IF0050 */
final string SQL_APS_ROH_SEND_GET = 
    \"SELECT vbeln, roh_matnr, badat, apsid, werks, arbpl, auart, zz_style, menge, \" +
    \"       meins, zz_buy_date, zebeln, zebelp, roh_menge, roh_meins, num_flag, reason_cd, \" +
    \"       apsid_seq, picode, pistat, pidate, pitime, \" +
    \"       mtart, day_menge, stlal, oa_flag, sobsl \" +
    \"  FROM csg.dro_mm_roh_requirement_variation \" +
    \" WHERE pistat = %s \" + 
    \"LIMIT %s \";
    
    
final string SQL_APS_ROH_SEND_SET =
    \" UPDATE csg.dro_mm_roh_requirement_variation t \" +
    \" SET picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" FROM (VALUES %s) AS v(vbeln, roh_matnr, badat, apsid, werks, apsid_seq) \" +
    \" WHERE t.vbeln = v.vbeln \" +
    \"   AND t.roh_matnr = v.roh_matnr \" +
    \"   AND t.badat = v.badat \" +
    \"   AND t.apsid = v.apsid \" +
    \"   AND t.werks = v.werks \" +
    \"   AND t.apsid_seq = v.apsid_seq \"
    ;


final string SQL_PLMIF002 = 
    \"SELECT apsid, werks, operation_code, sub_operation_code, building, \"+
    \"       arbpl, line, machine_prt, from_date, to_date, \"+
    \"       company, resource_type, over_short_type, retain_qty, actual_qty, \"+
    \"       required_qty,standard_daily_capa, required_daily_capa, caoa_adjust, \"+
    \"       count(*) over() AS tot_cnt \"+
    \"  FROM csg.dro_plm_rp_result \"+
    \" WHERE werks = %s and pistat = %s \"+
    \"ORDER BY apsid, werks, operation_code, sub_operation_code, building, arbpl, line, machine_prt, from_date \"+
    \"LIMIT %s \"+
    \"OFFSET %s \";

final string SQL_APS_SUB_CONTRACT_ORDER_GET = 
    \" select ord.scoid as scoid \" + 
    \" , ord.aps_if_date as apsi_if_date \" + 
    \" , peg.zdpeg as zdpeg \" + 
    \" , peg.peg_qty as peg_qty \" + 
    \" , peg.peg_uom as peg_uom \" + 
    \" , peg.peg_plant as zdpeg_plant \" + 
    \" , peg.peg_workcenter as zdpeg_wc \" + 
    \" , peg.peg_default_werks as pd_werks \" + 
    \" , peg.peg_default_ARBPL as pd_arbpl \" + 
    \" , ord.material_code as matnr \" + 
    \" , ord.vendor_code as lifnr \" + 
    \" , ord.plan_date_out as zoutdat \" + 
    \" , ord.plan_date_in as zindat \" + 
    \" , ord.from_plant as werks \" + 
    \" , ord.qty as menge \" + 
    \" , ord.uom as meins \" +
    \" from csg.dro_mm_fp_sco_order ord \" + 
    \" left outer join csg.dro_mm_fp_sco_peg peg on ord.scoid = peg.scoid and ord.aps_if_date = peg.aps_if_date \" + 
    \" where ord.pistat = %s \" + 
    \" LIMIT %s \";

final string SQL_APS_SUB_CONTRACT_ORDER_SET = 
    \"update csg.dro_mm_fp_sco_order \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (scoid, aps_if_date) in ( %s ) \" 
    ;

// APS-IF0060 QUERY
final string SQL_APSIF0060_GET = 
    \" select \" + 
    \"   apsid         \" + 
    \" , werks         \" + 
    \" , matnr         \" + 
    \" , vbeln         \" + 
    \" , tplnr         \" + 
    \" , arbpl         \" + 
    \" , pdate         \" + 
    \" , auart         \" + 
    \" , buy_date      \" + 
    \" , ogac_date     \" + 
    \" , c_gac_date    \" + 
    \" , menge         \" + 
    \" , meins         \" + 
    \" , picode        \" + 
    \" , pistat        \" + 
    \" , pidate        \" + 
    \" , pitime        \" + 
    \" from csg.dro_mm_orp_fga_plan \" + 
    \" where pistat = %s \" + 
    \" LIMIT %s \";

final string SQL_APSIF0060_SET = 
    \"update csg.dro_mm_orp_fga_plan \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (apsid, werks, matnr, vbeln, tplnr, arbpl, pdate) in ( %s ) \" 
    ;

// ==================== APS-IF 연속 생산 PO (한줄처리) -> DM 백업 ====================
final string SQL_DM_OrdHead = 
    \"INSERT INTO apsplan.dmif_fp_order_header \" + 
    \"       ( poid, podt, poseq, ptype, werks, lgort, auart, matnr, psttr, pedtr, \" + 
    \"         gsuzs, gluzs, menge, meins, arbpl, stlal, xmnga, ext01, ext02, ext03, picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (poid, podt, poseq) \" + 
    \"DO UPDATE SET \" + 
    \"   ptype=EXCLUDED.ptype, werks=EXCLUDED.werks, lgort=EXCLUDED.lgort, \" + 
    \"   auart=EXCLUDED.auart, matnr=EXCLUDED.matnr, psttr=EXCLUDED.psttr, \" + 
    \"   pedtr=EXCLUDED.pedtr, gsuzs=EXCLUDED.gsuzs, gluzs=EXCLUDED.gluzs, \" + 
    \"   menge=EXCLUDED.menge, meins=EXCLUDED.meins, stlal=EXCLUDED.stlal, \" + 
    \"   xmnga=EXCLUDED.xmnga, ext01=EXCLUDED.ext01, ext02=EXCLUDED.ext02, ext03=EXCLUDED.ext03, \" + 
    \"   arbpl=EXCLUDED.arbpl, picode=EXCLUDED.picode, pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate, pitime=EXCLUDED.pitime \";
    
final string SQL_DM_OrdDtl = 
    \"INSERT INTO apsplan.dmif_fp_order_detail \" + 
    \"     ( poid, dyseq, plndt, pseqe, matnr, mcs, color, psttr, pedtr, zdseq, \" + 
    \"       menge, meins, arbpl, line, zch04, zmold, bstmi, picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (poid, dyseq) \" + 
    \"DO UPDATE SET \" + 
    \"   plndt=EXCLUDED.plndt, pseqe=EXCLUDED.pseqe, \" + 
    \"   matnr=EXCLUDED.matnr, mcs=EXCLUDED.mcs, \" + 
    \"   color=EXCLUDED.color, psttr=EXCLUDED.psttr, \" + 
    \"   pedtr=EXCLUDED.pedtr, zdseq=EXCLUDED.zdseq, \" + 
    \"   menge=EXCLUDED.menge, meins=EXCLUDED.meins, \" + 
    \"   arbpl=EXCLUDED.arbpl, line=EXCLUDED.line, \" + 
    \"   zch04=EXCLUDED.zch04, zmold=EXCLUDED.zmold, \" + 
    \"   bstmi=EXCLUDED.bstmi, \" +
    \"   picode=EXCLUDED.picode, pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate, pitime=EXCLUDED.pitime \";
    
final string SQL_DM_OrdPeg = 
    \"INSERT INTO apsplan.dmif_fp_order_peg \" + 
    \"     ( poid, dyseq, plndt, pseqe, zdpeg_group, menge, meins, peg_default_werks_group, peg_default_arbpl_group, \" + 
    \"       picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (poid, dyseq, zdpeg_group) \" + 
    \"DO UPDATE SET \" + 
    \"   plndt=EXCLUDED.plndt, pseqe=EXCLUDED.pseqe, \" + 
    \"   menge=EXCLUDED.menge, meins=EXCLUDED.meins, \" + 
    \"   peg_default_werks_group=EXCLUDED.peg_default_werks_group, \" + 
    \"   peg_default_arbpl_group=EXCLUDED.peg_default_arbpl_group, \" + 
    \"   picode=EXCLUDED.picode, pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate, pitime=EXCLUDED.pitime \";
    
final string SQL_DM_OrdPrt = 
    \"INSERT INTO apsplan.dmif_fp_order_prt \" + 
    \"     ( poid, dyseq, plndt, pseqe, usr00, psnfh, patnr, equnr, ctime, pim, \" + 
    \"       meins, picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (poid, dyseq, usr00, psnfh) \" + 
    \"DO UPDATE SET \" + 
    \"   plndt=EXCLUDED.plndt, pseqe=EXCLUDED.pseqe, \" + 
    \"   patnr=EXCLUDED.patnr, equnr=EXCLUDED.equnr, \" + 
    \"   ctime=EXCLUDED.ctime, pim=EXCLUDED.pim, \" + 
    \"   meins=EXCLUDED.meins, picode=EXCLUDED.picode, \" + 
    \"   pistat=EXCLUDED.pistat, pidate=EXCLUDED.pidate, \" + 
    \"   pitime=EXCLUDED.pitime \";
    
final string SQL_DM_OrdDem = 
    \"INSERT INTO apsplan.dmif_fp_order_demand \" + 
    \"     ( poid, dyseq, plndt, pseqe, ebeln, ebelp, auart, augru, ogac, gac, \" + 
    \"       style_cd, zsize_t, fwerk, fline, fdate, full_yn, farbpl, \" +
    \"       picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" + 
    \"ON CONFLICT (poid, dyseq, ebeln, ebelp) \" + 
    \"DO UPDATE SET \" + 
    \"   plndt=EXCLUDED.plndt, pseqe=EXCLUDED.pseqe, \" + 
    \"   auart=EXCLUDED.auart, augru=EXCLUDED.augru, \" + 
    \"   ogac=EXCLUDED.ogac, gac=EXCLUDED.gac, \" + 
    \"   style_cd=EXCLUDED.style_cd, zsize_t=EXCLUDED.zsize_t, \" + 
    \"   fwerk=EXCLUDED.fwerk, fline=EXCLUDED.fline, \" + 
    \"   fdate=EXCLUDED.fdate, full_yn=EXCLUDED.full_yn, \" + 
    \"   farbpl=EXCLUDED.farbpl, \" + 
    \"   picode=EXCLUDED.picode, pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate, pitime=EXCLUDED.pitime \";



   
final string SQL_APSIF0061_GET = 
    \" SELECT \" + 
    \"   defect_no, matnr, menge, meins, poid, \" + 
    \"   dyseq, op_cd, work_center, scrap_date, scrap_time, order_type \" + 
    \"   picode, pistat, pidate, pitime \" +
    \"   FROM quality.dmif_scrap_result_info \" + 
    \" WHERE pistat = %s \";


final string SQL_APSIF0061_UPSERT = 
    \" INSERT INTO csg.dri_qm_scrap_info \" +
    \" ( defect_no, matnr, menge, uom, poid, \" +
    \" dyseq, op_cd, work_center, scrap_date, scrap_time, order_type, \" +
    \" picode, pistat, pidate, pitime ) \" +
    \" VALUES %s \" +
    \" ON CONFLICT (defect_no, matnr) \" +
    \" DO UPDATE SET  \" +
    \"   menge=EXCLUDED.menge  \" +
    \" , uom=EXCLUDED.uom  \" +
    \" , poid=EXCLUDED.poid  \" +
    \" , dyseq=EXCLUDED.dyseq  \" +
    \" , op_cd=EXCLUDED.op_cd  \" +
    \" , work_center=EXCLUDED.work_center  \" +
    \" , scrap_date=EXCLUDED.scrap_date  \" +
    \" , scrap_time=EXCLUDED.scrap_time  \" +
    \" , order_type=EXCLUDED.order_type  \" +
    \" , picode=EXCLUDED.picode  \" +
    \" , pistat=EXCLUDED.pistat  \" +
    \" , pidate=EXCLUDED.pidate  \" +
    \" , pitime=EXCLUDED.pitime  \" 
    ;


final string SQL_APSIF0061_SET = 
    \" UPDATE quality.dmif_scrap_result_info \" + 
    \"    SET picode = %s, \" + 
    \"        pistat = %s, \" + 
    \"        pidate = %s, \" + 
    \"        pitime = %s \" + 
    \"  WHERE (defect_no) in ( %s ) \" ;

final string SQL_QMIF001_GET = 
    \" SELECT defect_no, poid, apsid, prev_poid, prev_apsid, matnr, cast(menge as varchar(20)) as menge, proc_typ \" + 
    \" FROM quality.dmif_defect_return \" + 
    \" WHERE pistat is null or pistat = %s \";
 
final string SQL_QMIF001_INSERT = 
    \" INSERT INTO csg.dri_dm_defective_returned_po \" + 
    \"     ( defectivno, poid, apsid, prev_poid, prev_apsid, matnr, menge, proc_typ,  \" + 
    \"         pistat, pidate, pitime )  \" + 
    \" VALUES %s \";


final string SQL_QMIF001_SET = 
    \" UPDATE quality.dmif_defect_return t \" +
    \" SET picode = %s, \" +
    \"     pistat = %s, \" +
    \"     pidate = %s, \" +
    \"     pitime = %s \" +
    \" FROM (VALUES %s) AS v(defect_no, poid, apsid, prev_poid, prev_apsid, matnr) \" +
    \" WHERE (t.defect_no, t.poid, t.apsid, t.prev_poid, t.prev_apsid, t.matnr) \" +
    \"       = (v.defect_no, v.poid, v.apsid, v.prev_poid, v.prev_apsid, v.matnr) \";


// Get Product Master
final string SQL_APSIF0065 = 
    \"INSERT INTO csg.dri_plm_style_info \" + 
    \"     ( product_cd, product_factory, product_desc, nike_category, dev_season, \" + 
    \"        dev_style, dev_year, classification, model_id, ipw, create_dttm, \" + 
    \"        update_dttm, picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" +
    \"ON CONFLICT (product_cd, product_factory) \" +
    \"DO UPDATE SET \" +
    \"   product_desc = EXCLUDED.product_desc,       nike_category = EXCLUDED.nike_category, \" +
    \"   dev_season = EXCLUDED.dev_season,           dev_style = EXCLUDED.dev_style, \" +
    \"   dev_year = EXCLUDED.dev_year,               classification = EXCLUDED.classification, \" +
    \"   model_id = EXCLUDED.model_id,               ipw = EXCLUDED.ipw, \" +
    \"   create_dttm = EXCLUDED.create_dttm,         update_dttm = EXCLUDED.update_dttm, \" +
    \"   picode = EXCLUDED.picode,                   pistat = EXCLUDED.pistat, \" +
    \"   pidate = EXCLUDED.pidate,                   pitime = EXCLUDED.pitime \" ;



final string SQL_PLMIF002_SEL = 
    \" SELECT apsid, werks, operation_code, sub_operation_code, building,   \" + 
    \"        arbpl, line, machine_prt, from_date, to_date,   \" + 
    \"        company, resource_type, over_short_type, retain_qty, actual_qty,   \" + 
    \"        required_qty, standard_daily_capa, required_daily_capa, caoa_adjust,   \" + 
    \"        count(*) over() AS tot_cnt   \" + 
    \"   FROM csg.dro_plm_rp_result   \" + 
    \"  WHERE pistat = %s   \" + 
    \" ORDER BY apsid, werks, operation_code, sub_operation_code, building, arbpl, line, machine_prt, from_date   \" + 
    \" LIMIT %s OFFSET %s \";

final string SQL_PLMIF002_UP = 
    \" UPDATE csg.dro_plm_rp_result   \" + 
    \"    SET pistat = 'S'  \" + 
    \"  WHERE apsid = %s AND werks = %s AND operation_code = %s   \" + 
    \"    AND sub_operation_code = %s AND building = %s AND arbpl = %s   \" + 
    \"    AND line = %s AND machine_prt = %s AND from_date = %s  \";




final string SQL_APSIF0067_GET = 
    \" select \" + 
    \"   apsid        \" + 
    \" , werks        \" + 
    \" , matnr        \" + 
    \" , lotno        \" + 
    \" , pdate        \" + 
    \" , arbpl        \" + 
    \" , tplnr        \" + 
    \" , menge        \" + 
    \" , meins        \" + 
    \" , buy_date     \" + 
    \" , vbeln        \" + 
    \" , auart        \" + 
    \" , o_gac_date   \" + 
    \" , c_gac_date   \" + 
    \" , picode       \" + 
    \" , pistat       \" + 
    \" , pidate       \" + 
    \" , pitime       \" + 
    \" from csg.dro_mm_orp_fga_plan \" + 
    \" where pistat = %s \" + 
    \" LIMIT %s \";

final string SQL_APSIF0067_SET = 
    \"update csg.dro_mm_orp_fga_plan \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (apsid, werks, matnr, lotno, pdate, arbpl) in ( %s ) \" 
    ;

final string SQL_APSIF0068_GET = 
    \" select \" + 
    \"   apsid        \" + 
    \" , lotno        \" + 
    \" , vbeln        \" + 
    \" , matnr        \" + 
    \" , ebeln        \" + 
    \" , ebelp        \" + 
    \" , auart        \" + 
    \" , menge        \" + 
    \" , meins        \" + 
    \" , buy_date     \" + 
    \" , c_gac_date   \" + 
    \" , o_gac_date   \" + 
    \" , oa_flag      \" + 
    \" , close_yn      \" + 
    \" , picode       \" + 
    \" , pistat       \" + 
    \" , pidate       \" + 
    \" , pitime       \" + 
    \" from csg.dro_mm_mrp_lotgroup_info \" + 
    \" where pistat = %s \" + 
    \" LIMIT %s \";

final string SQL_APSIF0068_SET = 
    \"update csg.dro_mm_mrp_lotgroup_info \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (apsid, lotno, vbeln) in ( %s ) \" ;


final string SQL_APSIF0058_GET = 
    \" select \" + 
    \"   apsid           \" + 
    \" , lotno           \" + 
    \" , roh_matnr       \" + 
    \" , badat           \" + 
    \" , werks           \" + 
    \" , arbpl           \" + 
    \" , apsid_seq       \" + 
    \" , vbeln           \" + 
    \" , auart           \" + 
    \" , zz_style        \" + 
    \" , menge           \" + 
    \" , meins           \" + 
    \" , zz_buy_date     \" + 
    \" , zebeln          \" + 
    \" , zebelp          \" + 
    \" , roh_menge       \" + 
    \" , roh_meins       \" + 
    \" , num_flag        \" + 
    \" , reason_cd       \" + 
    \" , mtart           \" + 
    \" , sobsl           \" + 
    \" , day_menge       \" + 
    \" , stlal           \" + 
    \" , oa_flag         \" + 
    \" , picode          \" + 
    \" , pistat          \" + 
    \" , pidate          \" + 
    \" , pitime          \" + 
    \" from csg.dro_mm_roh_requirement_variation \" + 
    \" where pistat = %s \" + 
    \" LIMIT %s \";

final string SQL_APSIF0058_SET = 
    \"update csg.dro_mm_roh_requirement_variation \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (apsid, lotno, roh_matnr, badat, werks, arbpl, apsid_seq) in ( %s ) \" ;

final string SQL_APSIF0070_GET = 
    \" select \" + 
    \"   if_id         \" + 
    \" , plant         \" + 
    \" , vendor_code   \" + 
    \" , matnr         \" + 
    \" , routing_no    \" + 
    \" , uom           \" + 
    \" , unit_price    \" + 
    \" , lead_time     \" + 
    \" , delete_yn     \" + 
    \" , create_date   \" + 
    \" , create_time   \" + 
    \" , valid_from    \" + 
    \" , valid_to      \" + 
    \" , period_unit_price \" + 
    \" , picode        \" + 
    \" , pistat        \" + 
    \" , pidate        \" + 
    \" , pitime        \" + 
    \" from csg.dro_mm_sco_inforecord \" + 
    \" where pistat = %s \" + 
    \" order by if_id asc \"  +
    \" LIMIT %s \";
    
final string SQL_APSIF0070_SET = 
    \"update csg.dro_mm_sco_inforecord \" +
    \"   set picode = %s, pistat = %s, pidate = %s, pitime = %s \" +
    \" where (if_id) in ( %s ) \" ;
    
    

final string SQL_APSIF0070_BATCH_GET =
    \"select if_id, plant, vendor_code, matnr, routing_no, uom, \" +
    \"unit_price, lead_time, delete_yn, valid_from, valid_to, period_unit_price, \" +
    \"create_date, create_time, rtrim(picode) as picode, rtrim(pistat) as pistat, \" +
    \"rtrim(pidate) as pidate, rtrim(pitime) as pitime \" +
    \"from csg.dro_mm_sco_inforecord \" +
    \"where pistat = ? order by if_id asc\";

final string SQL_APSIF0070_BATCH_SET =
    \"update csg.dro_mm_sco_inforecord \" +
    \"set picode = ?, pistat = ?, pidate = ?, pitime = ? \" +
    \"where pistat = ? and if_id = any(string_to_array(?, ',')::bigint[])\";

final string SQL_APSIF0070_APS_SEND_MARK= 
\"\"\" 
    update csg.dro_mm_sco_inforecord 
       set picode = 'APS-IF0070', 
           pistat = ? , 
           pidate = TO_CHAR(now(), 'yyyymmdd'), 
           pitime = TO_CHAR(now(), 'hh24miss') 
     where pistat = ?  
\"\"\" ;

final string SQL_APSIF0070_APS_GET= 
\"\"\"
    select if_id, plant, vendor_code, matnr, routing_no, uom, 
           unit_price, lead_time, delete_yn, valid_from, valid_to, period_unit_price, 
           create_date, create_time, 
           rtrim(picode) as picode, rtrim(pistat) as pistat, 
           rtrim(pidate) as pidate, rtrim(pitime) as pitime
      from csg.dro_mm_sco_inforecord
     where pistat = ?
\"\"\"  ;

final string SQL_APSIF070_APS_SEND_UP= 
\"\"\" 
    update csg.dro_mm_sco_inforecord 
       set picode = ?, 
           pistat = ? 
     where pistat = ?  
\"\"\" ;



final string SQL_APSIF071_HEADER =
    \"select h.scoid, h.plndt, h.pseqe, h.ptype, \" +
    \"to_char(to_date(h.plndt, 'YYYYMMDD'), 'YYYY-MM-DD') as plndt_send, \" +
    \"to_char(to_date(h.plan_date_out_start, 'YYYYMMDD'), 'YYYY-MM-DD') as zoutdat_s, \" +
    \"to_char(to_date(h.plan_date_out_end, 'YYYYMMDD'), 'YYYY-MM-DD') as zoutdat_e, \" +
    \"h.from_plant, h.matnr, h.vendor_code, \" +
    \"cast(h.qty as double precision) as menge, h.uom, \" +
    \"cast(h.xmnga as double precision) as xmnga \" +
    \"from csg.dro_mm_fp_sco_header  h where h.pistat = ? \" +
    \"order by h.scoid, h.plndt, h.pseqe\";

final string SQL_APSIF071_DETAIL =
    \"select d.scoid, d.dyseq, d.plndt, d.pseqe, \" +
    \"to_char(to_date(d.plndt, 'YYYYMMDD'), 'YYYY-MM-DD') as plndt_send, \" +
    \"to_char(to_date(d.plan_date_out, 'YYYYMMDD'), 'YYYY-MM-DD') as zoutdat, \" +
    \"to_char(to_date(d.plan_date_in, 'YYYYMMDD'), 'YYYY-MM-DD') as zindat, \" +
    \"d.from_plant, cast(d.qty as double precision) as menge, d.uom \" +
    \"from csg.dro_mm_fp_sco_detail  d where d.pistat = ? \" +
    \"order by d.scoid, d.dyseq, d.plndt, d.pseqe\";

// 중요: PEG는 연결된 Detail이 PISTAT='R'인 동안 먼저 조회한다.
final string SQL_APSIF071_PEG =
    \"select p.scoid, p.dyseq, p.plndt, p.pseqe, p.zdpeg, \" +
    \"to_char(to_date(p.plndt, 'YYYYMMDD'), 'YYYY-MM-DD') as plndt_send, \" +
    \"cast(coalesce(p.peg_qty, 0) as double precision) as peg_qty, \" +
    \"p.peg_meins, p.peg_plant, p.peg_workcenter, \" +
    \"p.peg_default_werks, p.peg_default_arbpl \" +
    \"from csg.dro_mm_fp_sco_peg p where exists (\" +
    \"select 1 from csg.dro_mm_fp_sco_detail d where d.pistat = ? \" +
    \"and p.scoid = d.scoid and p.dyseq = d.dyseq \" +
    \"and p.plndt = d.plndt and p.pseqe = d.pseqe) \" +
    \"order by p.scoid, p.dyseq, p.plndt, p.pseqe, p.zdpeg\";

// SAP 응답 확인 후 이번 요청에 담은 원본 키만 갱신한다.
// PEG에는 전송 관리 컬럼이 없다. Header를 먼저 갱신하고 Detail을 마지막에 갱신한다.
final string SQL_APSIF071_HEADER_SET =
    \"update csg.dro_mm_fp_sco_header  set picode=?, pistat=?, pidate=?, pitime=? \" +
    \"where pistat='R' and scoid=? and plndt=? and pseqe=?\";
final string SQL_APSIF071_DETAIL_SET =
    \"update csg.dro_mm_fp_sco_detail  set picode=?, pistat=?, pidate=?, pitime=? \" +
    \"where pistat='R' and scoid=? and plndt=? and pseqe=? and dyseq=?\";

final string SQL_APSIF0072_GET = 
\"\"\"
    select apsid, lotno, roh_matnr, badat, werks, arbpl, 
           apsid_seq, vbeln, auart, zz_style, menge, 
           meins, zz_buy_date, zebeln, zebelp, roh_menge, 
           roh_meins, mtart, sobsl, day_menge, stlal, 
           picode, pistat, pidate, pitime
      from csg.dro_mm_roh_requirement_variation_org
     where pistat = %s 
     limit %s 
\"\"\"  ;

final string SQL_APSIF0072_SET = 
\"\"\"
    update csg.dro_mm_roh_requirement_variation_org 
       set picode = %s, pistat = %s, pidate = %s, pitime = %s 
     where (apsid, lotno, roh_matnr, badat, werks, arbpl, apsid_seq) in ( %s ) 
\"\"\"  ;

",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}