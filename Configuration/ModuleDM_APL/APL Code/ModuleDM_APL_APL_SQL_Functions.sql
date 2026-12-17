{
  "Key": "DR1758077265040",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 57,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "/* postgreSQL */
// DM-IF012 Move List 입/출고
final string SQL_DMIF012 =   
\"\"\"
    select vbeln as vbeln, 
           posnr as posnr, 
           move_io_cd as move_io_cd, 
           scan_seq as zseq, 
           material_code as matnr, 
           movement_date as lfdat, 
           movement_time as uzeit, 
           from_plant as reswk,
           from_destination_code as farbpl,
           to_plant as werks, 
           to_destination_code as arbpl, 
           qty as menge,
           uom as meins
    from mes.dmmv_scan_movelist
    where pistat = ? 
    order by vbeln, posnr
\"\"\" ;

final string SQL_DMIF012_STAT = 
    \"update mes.dmmv_scan_movelist \" +
    \"   set pistat = ?, pidate = ?, pitime = ? \" +
    \" where pistat = ? \";

final string SQL_DMIF012_RESULT = 
    \"update mes.dmmv_scan_movelist \" +
    \"   set pistat = ? \" +
    \" where pistat = ? \";
    
// DM-IF001 기능위치 수신('Get Functional Location)
final string SQL_DMIF001 =
\"INSERT INTO master.dmbs_funcloc_master_temp \" +
\"       ( werks, tplnr, pltxt, herst, level, lvcd, lvtxt, process, tplma, arbpl, \" +
\"         lvorm, aedat, aezet, pidate, pitime, picode, pistat, \" +
\"         zz_datuv, zz_assyline, zz_remark ) \" +
\"VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
\"         ?, ?, ?, ?, ?, ?, ?, ?, ?, ? ) \" +
\"ON CONFLICT (werks, tplnr) \" +
\"DO UPDATE SET \" +
\"     pltxt=?, herst=?, level=?, lvcd=?, lvtxt=?, \" +
\"     process=?, tplma=?, arbpl=?, lvorm=?, aedat=?, \" +
\"     aezet=?, pidate=?, pitime=?, picode=?, pistat=?, \" +
\"     zz_datuv=?, zz_assyline=?, zz_remark=? \";

// DM-IF001 기능위치 수신('Get Functional Location)
// 전체 삭제 후 Insert로 변경
final string SQL_DMIF001_DEL = 
\"DELETE FROM master.dmbs_funcloc_master_temp \" +
\" WHERE werks = %s \";
 
final string SQL_DMIF001_INS = 
\"INSERT INTO master.dmbs_funcloc_master_temp \" +
\"       ( werks, tplnr, pltxt, herst, level, lvcd, lvtxt, process, tplma, arbpl, \" +
\"         lvorm, aedat, aezet, zz_datuv, zz_assyline, zz_remark, pidate, pitime, picode, pistat ) \" +
\"VALUES %s \";

final string SQL_DMIF001_FUNC =  
    \"SELECT master.fn_dmbs_post_funcloc_master();\";

// DM-IF002 워크센터 수신(Get Work Center)
final string SQL_DMIF002 = 
\"INSERT INTO master.dmbs_workcenter_master \" +
\"       ( werks, arbpl, ktext1, begzt, endzt, pause, txt, kostl,  \" +
\"         picode, pidate, pitime, pistat ) \" +
\"VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, \" +
\"         ?, ? ) \"+
    \"ON CONFLICT (werks, arbpl) \" +
    \"DO UPDATE SET \" +
    \"    ktext1 = EXCLUDED.ktext1, begzt = EXCLUDED.begzt, \" +
    \"    endzt = EXCLUDED.endzt,   pause = EXCLUDED.pause, \" +
    \"    txt = EXCLUDED.txt,       kostl = EXCLUDED.kostl, \" +
    \"    picode = EXCLUDED.picode, pidate = EXCLUDED.pidate, \"+
    \"    pitime = EXCLUDED.pitime, pistat = EXCLUDED.pistat \";
    
final string SQL_DMIF002_PY =  
\"INSERT INTO master.dmbs_workcenter_master \" +
\"       ( werks, arbpl, ktext1, begzt, endzt, pause, stand, kostl,  \" +
\"         lgort, lvorm, \" +
\"         picode, pidate, pitime, pistat ) \" +
\"VALUES %s \"+
    \"ON CONFLICT (werks, arbpl) \" +
    \"DO UPDATE SET \" +
    \"    ktext1 = EXCLUDED.ktext1, begzt = EXCLUDED.begzt, \" +
    \"    endzt = EXCLUDED.endzt,   pause = EXCLUDED.pause, \" +
    \"    stand = EXCLUDED.stand, \" +
    \"    kostl = EXCLUDED.kostl, \" +
    \"    lgort = EXCLUDED.lgort, \" +
    \"    lvorm = EXCLUDED.lvorm, \" +
    \"    picode = EXCLUDED.picode, pidate = EXCLUDED.pidate, \"+
    \"    pitime = EXCLUDED.pitime, pistat = EXCLUDED.pistat \";

// DM-IF003 설비마스터 수신('Get Equipment Master)
// Delete/Insert 처리
final string SQL_DMIF003_DELETE_PY = 
    \"DELETE FROM master.dmif_equipment_master_erp_temp WHERE werks = %s\";    


final string SQL_DMIF003_INSERT_PY = 
    \"INSERT INTO master.dmif_equipment_master_erp_temp \" +
    \"        ( werks, equnr, eqktx, arbpl, line_cd, eqtyp, eqart, zstat, \" +
    \"          txt04, txt30, tplnr, zmac, submt, zz_eq_stlv1, zz_eq_stlv2, \" +
    \"\t\t   zz_eq_stn_type, zz_eq_stn_qty, zz_eq_lay_qty, zz_eq_inj_qty, zz_eq_scr_qty, \" +
    \"          zz_eq_mchead, picode, pidate, pitime, pistat ) \" +
    \"VALUES %s \";

final string SQL_DMIF003_SEL_CNT = 
    \"SELECT COUNT(*) FROM master.dmif_equipment_master_erp_temp WHERE werks = %s\";
    
final string SQL_DMIF003_PROC = 
    \"CALL master.p_eqbc_post_equip_master()\";


final string SQL_DMIF004_PY= 
    \"INSERT INTO mes.dmif_erp_dispatching \" +
    \"( dspid, prod_order, prod_seq, dsdat, dsseq, zsseq, next_dspid, plant, work_center, line_cd, \" +
    \"  equip_id, station_no, station_type, dsqty, uom, mold_prt, mold_tool, mold_pim, cycle_time, fga_size, \" +
    \"  mat_size, fga_date, fga_line, style_cd, shift, part_cd, part_name, cut_layer, cut_die, gender, \" +
    \"  shift_date, shift_time, mac_layer, part_no, part_per_pairs, next_op, material, part_material, apsid, \" +
    \"  cut_lr, tpu_material, pu_airbag_cd, pu_airbag_color, pu_airbag_size, zz_count, station_id, zmac, \" +
    \"  mcs, color, stmold, \" +
    \"  picode, pistat, pidate, pitime) \" + 
    \"VALUES %s \" ;

// DM-IF005 설비 마스터 수신
final string SQL_DMIF005 = 
\"INSERT INTO master.dmbs_equipment_type \" +
\"\t   ( zz_eq_stlv1, zz_eq_stlv1_nm, zz_eq_stlv2, zz_eq_stlv2_nm, picode, pidate, pitime, pistat )\" +
\"VALUES ( %s, %s, %s, %s, 'DMIF005', TO_CHAR(now(), 'yyyymmdd'), TO_CHAR(now(), 'hh24miss'), 'S')\" +
\"\tON CONFLICT (zz_eq_stlv1, zz_eq_stlv2)\" +
\"\tDO UPDATE SET \" +
\"\t   zz_eq_stlv1_nm = EXCLUDED.zz_eq_stlv1_nm, \" +
\"\t   zz_eq_stlv2_nm = EXCLUDED.zz_eq_stlv2_nm, \" +
\"\t   picode = EXCLUDED.picode, \" +
\"\t   pidate = EXCLUDED.pidate, \" +
\"\t   pitime = EXCLUDED.pitime, \" +
\"\t   pistat = EXCLUDED.pistat \";

// DF-IF006 공정 마스터 수신
final string SQL_DMIF006_H =
\"INSERT INTO master.dmbs_operation_master_h \" +
\"       ( operation_cd, operation_name, picode, pistat, pidate, pitime) \" +
\"VALUES ( ?, ?, ?, ?, TO_CHAR(now(), 'yyyymmdd'), TO_CHAR(now(), 'hh24miss')) \" +
\"ON CONFLICT (operation_cd) \" +
\"DO UPDATE SET \" +
\"    operation_name = EXCLUDED.operation_name, \" +
\"    picode = EXCLUDED.picode, pistat = EXCLUDED.pistat, \" +
\"    pidate = EXCLUDED.pidate, pitime = EXCLUDED.pitime \";

final string SQL_DMIF006_D =
\"INSERT INTO master.dmbs_operation_master_d \" +
\"       ( operation_cd, sub_op_cd, sub_op_name, sub_op_seq, picode, pistat, pidate, pitime) \" +
\"VALUES ( ?, ?, ?, ?, ?, ?, TO_CHAR(now(), 'yyyymmdd'), TO_CHAR(now(), 'hh24miss')) \" +
\"ON CONFLICT (operation_cd, sub_op_cd) \" +
\"DO UPDATE SET \" +
\"    sub_op_name = EXCLUDED.sub_op_name, sub_op_seq = EXCLUDED.sub_op_seq, \" +
\"    picode = EXCLUDED.picode, pistat = EXCLUDED.pistat, \" +
\"    pidate = EXCLUDED.pidate, pitime = EXCLUDED.pitime \";

    
// DF-IF007 생산 실적 송신
final string SQL_DMIF007_SEL = 
    \" SELECT zifno, zgubun, werks, aufnr, apsid, matnr, budat, arbpl, menge, meins, \" +
    \" \t     lgort, zfinal, zdsht, zscdt, zsctm, zorbqty \" +
    \"   FROM mes.dmif_prod_order_confirm \" +
    \"  WHERE pistat = ? \";
    
final string SQL_DMIF007_UP = 
    \" UPDATE mes.dmif_prod_order_confirm \" + 
    \"    SET picode = ?, pistat = ?, pidate = ?, pitime = ? \" + 
    \"  WHERE pistat = ? \";

// Production Order Header Info
final string SQL_DMIF008 = 
    \"INSERT INTO mes.dmpd_prod_order_header \" +
    \" ( poid, podt, poseq, ptype, werks, lgort, auart, zgubn, matnr, psttr, \" +
    \"   pedtr, gsuzs, gluzs, menge, meins, arbpl, zmnga, picode, pistat, pidate, pitime ) \" +
    \"VALUES %s \" +
    \"ON CONFLICT (poid) \" +
    \"DO UPDATE SET \" +
    \"   poseq=EXCLUDED.poseq,   ptype=EXCLUDED.ptype, \" +
    \"   werks=EXCLUDED.werks,   lgort=EXCLUDED.lgort, \" +
    \"   auart=EXCLUDED.auart,   zgubn=EXCLUDED.zgubn, \" +
    \"   matnr=EXCLUDED.matnr,   psttr=EXCLUDED.psttr, \" +
    \"   pedtr=EXCLUDED.pedtr,   gsuzs=EXCLUDED.gsuzs, \" +
    \"   gluzs=EXCLUDED.gluzs,   menge=EXCLUDED.menge, \" +
    \"   meins=EXCLUDED.meins,   arbpl=EXCLUDED.arbpl, \" +
    \"   zmnga=EXCLUDED.zmnga,   \" +    
    \"   picode=EXCLUDED.picode, pistat=EXCLUDED.pistat, \" +
    \"   pidate=EXCLUDED.pidate, pitime=EXCLUDED.pitime \";
    
    
final string SQL_DMIF009_PY = 
    \"INSERT INTO master.dmbs_material \" + 
    \"\t   ( matnr, mtart, matkl, wgbez, zzmaktx, meins, attyp, attypnm, lvorm, laeda, \" +
    \"\t     ersda, ersdaf, ersdat, maktx, picode, pistat, pidate, pitime) \" +
    \"VALUES %s \" + 
    \"ON CONFLICT (matnr, mtart) \" +
    \"DO UPDATE SET  \" +
    \"\t\tmatkl =EXCLUDED.matkl,      wgbez  =EXCLUDED.wgbez,  \" +
    \"\t\tzzmaktx =EXCLUDED.zzmaktx,  meins  =EXCLUDED.meins,  \" +
    \"\t\tattyp =EXCLUDED.attyp,      attypnm=EXCLUDED.attypnm,  \" +
    \"\t\tlvorm =EXCLUDED.lvorm,      laeda  =EXCLUDED.laeda,  \" +
    \"\t\tersda =EXCLUDED.ersda,      ersdaf =EXCLUDED.ersdaf,  \" +
    \"\t\tersdat=EXCLUDED.ersdat,     maktx =EXCLUDED.maktx,  \" +
    \"       picode =EXCLUDED.picode,    pistat=EXCLUDED.pistat, \" + 
    \"       pidate =EXCLUDED.pidate,    pitime=EXCLUDED.pitime \" ;

// DM-IF010 BOM 정보 수신
final string SQL_DMIF010 = 
    \"INSERT INTO master.dmbs_bom \" +
    \" ( werks, zimat, matnr, maktx, mtart, wgbez, stlty, stlal, stlnr, xtlnr, \" +
    \"   bmeng, bmein, stlkn, idnrk, imaktx, imtart, menge, meins, stufe, wegxx, \" +
    \"   vwegx, picode, pistat, pidate, pitime, posnr, satnr) \" +
    \" VALUES %s \" +
    \"ON CONFLICT (werks, zimat, matnr, stlty, stlal, stlnr, stlkn, idnrk, wegxx, posnr) \" +
    \"DO UPDATE SET  \" +
    \"   maktx=EXCLUDED.maktx,   mtart=EXCLUDED.mtart, \" +
    \"   wgbez=EXCLUDED.wgbez,   xtlnr=EXCLUDED.xtlnr, \" +
    \"   bmeng=EXCLUDED.bmeng,   bmein=EXCLUDED.bmein, \" +
    \"   imaktx=EXCLUDED.imaktx, imtart=EXCLUDED.imtart, \" +
    \"   menge=EXCLUDED.menge,   meins=EXCLUDED.meins, \" +
    \"   stufe=EXCLUDED.stufe,   satnr=EXCLUDED.satnr,  \" +
    \"   vwegx=EXCLUDED.vwegx,   picode=EXCLUDED.picode, \" +
    \"   pistat=EXCLUDED.pistat, pidate=EXCLUDED.pidate, \" +
    \"   pitime=EXCLUDED.pitime \";
    
// DM-IF010 BOM DR 수신 건수
final string SQL_DMIF010_CNT = 
    \"INSERT INTO master.dmbs_bom_count \" +
    \" ( werks, stlal, satnr, cnt, \" +
    \"   picode, pistat, pidate, pitime) \" +
    \" VALUES %s \" +
    \"ON CONFLICT (werks, stlal, satnr) \" +
    \"DO UPDATE SET  \" +
    \"   cnt=EXCLUDED.cnt,   picode=EXCLUDED.picode, \" +
    \"   pistat=EXCLUDED.pistat, pidate=EXCLUDED.pidate, \" +
    \"   pitime=EXCLUDED.pitime \";

final string SQL_DMIF010T_MATNR_SEL = 
    \"SELECT MATNR FROM TB_DR_DMIF010_MATNR ORDER BY MATNR\";

// DM-IF013\t자재 특성치 수신(ERP Material Characteristic)
final string SQL_DMIF013 = 
        \"INSERT INTO master.dmbs_material_characteristic \" + 
        \"\t   ( material, char_name, char_value, char_desc, lvorm,  \" +
        \"\t     picode, pistat, pidate, pitime ) \" +
        \"VALUES %s \" +
        \"ON CONFLICT (material, char_name) \" +
        \"DO UPDATE SET  \" +
        \"\t\tchar_value=EXCLUDED.char_value,  \" +
        \"\t\tchar_desc=EXCLUDED.char_desc,  \" +
        \"\t\tlvorm=EXCLUDED.lvorm,  \" +
        \"\t\tpicode=EXCLUDED.picode,  \" +
        \"\t\tpistat=EXCLUDED.pistat,  \" +
        \"\t\tpidate=EXCLUDED.pidate,  \" +
        \"\t\tpitime=EXCLUDED.pitime \" ;

final string SQL_DMIF015 = 
    \"INSERT INTO mes.dmif_prod_order_detail \" + 
    \"      ( po_id, aps_id, order_number, create_date, order_version, plan_type, plant, material_code, zcf_seq, order_qty, \" + 
    \"        unit_cd, po_qty, work_center, storage_location, zcf_work_date, zcf_shift_cd, zcf_hh, zcf_op_cd, zcf_op_nm, zcf_line_cd, \" + 
    \"        zcf_line_nm, zcf_machine_cd, zcf_machine_nm, zcf_nt_order_number, zcf_nt_order_quantity, zcf_nt_df_plant, zcf_nt_df_work_center, zcf_size_cd, zcf_model_cd, zcf_model_nm, \" + 
    \"        zcf_style_cd, zcf_style_nm, zcf_gender_cd, zcf_part_cd, zcf_part_nm, zcf_mcs_cd, zcf_mcs_color_cd, zcf_mcs_color_nm, zcf_mcs_option, zcf_batch_size, \" + 
    \"        zcf_child_mat, material_nm, zcf_raw_mat, zcf_ebeln, zcf_ebelp, zcf_fa_line, zcf_fa_date, zcf_fa_work_center, zcf_bom_version, zcf_if_count, \" +
    \"        zcf_prt, zcf_vendor_yn, zcf_upl_to_work_center, zcf_upl_to_line_cd, zcf_upl_to_style_cd, \" +
    \"        pidate, pitime, picode, pistat )\" +
    \" VALUES %s \" + 
    \"   ON CONFLICT (po_id, order_number, create_date)\" + 
    \"   DO UPDATE SET\" + 
    \"       aps_id = EXCLUDED.aps_id,  \" + 
    \"       order_version = EXCLUDED.order_version,        plan_type = EXCLUDED.plan_type, \" + 
    \"       plant = EXCLUDED.plant,                        material_code = EXCLUDED.material_code, \" + 
    \"       zcf_seq = EXCLUDED.zcf_seq,                    order_qty = EXCLUDED.order_qty, \" + 
    \"       unit_cd = EXCLUDED.unit_cd,                    po_qty = EXCLUDED.po_qty, \" + 
    \"       work_center = EXCLUDED.work_center,            storage_location = EXCLUDED.storage_location, \" + 
    \"       zcf_work_date = EXCLUDED.zcf_work_date,        zcf_shift_cd = EXCLUDED.zcf_shift_cd, \" + 
    \"       zcf_hh = EXCLUDED.zcf_hh,                      zcf_op_cd = EXCLUDED.zcf_op_cd, \" + 
    \"       zcf_op_nm = EXCLUDED.zcf_op_nm,                zcf_line_cd = EXCLUDED.zcf_line_cd, \" + 
    \"       zcf_line_nm = EXCLUDED.zcf_line_nm,            zcf_machine_cd = EXCLUDED.zcf_machine_cd, \" + 
    \"       zcf_machine_nm = EXCLUDED.zcf_machine_nm,      zcf_nt_order_number = EXCLUDED.zcf_nt_order_number, \" + 
    \"       zcf_nt_order_quantity = EXCLUDED.zcf_nt_order_quantity,        zcf_nt_df_plant = EXCLUDED.zcf_nt_df_plant, \" +
    \"       zcf_nt_df_work_center = EXCLUDED.zcf_nt_df_work_center,        zcf_size_cd = EXCLUDED.zcf_size_cd, \" +
    \"       zcf_model_cd = EXCLUDED.zcf_model_cd,          zcf_model_nm = EXCLUDED.zcf_model_nm, \" + 
    \"       zcf_style_cd = EXCLUDED.zcf_style_cd,          zcf_style_nm = EXCLUDED.zcf_style_nm, \" + 
    \"       zcf_gender_cd = EXCLUDED.zcf_gender_cd,        zcf_part_cd = EXCLUDED.zcf_part_cd, \" + 
    \"       zcf_part_nm = EXCLUDED.zcf_part_nm,            zcf_mcs_cd = EXCLUDED.zcf_mcs_cd, \" + 
    \"       zcf_mcs_color_cd = EXCLUDED.zcf_mcs_color_cd,  zcf_mcs_color_nm = EXCLUDED.zcf_mcs_color_nm, \" + 
    \"       zcf_mcs_option = EXCLUDED.zcf_mcs_option,      zcf_batch_size = EXCLUDED.zcf_batch_size, \" + 
    \"       zcf_child_mat = EXCLUDED.zcf_child_mat,        material_nm = EXCLUDED.material_nm, \" + 
    \"       zcf_raw_mat = EXCLUDED.zcf_raw_mat,            zcf_ebeln = EXCLUDED.zcf_ebeln, \" + 
    \"       zcf_ebelp = EXCLUDED.zcf_ebelp,                zcf_fa_line = EXCLUDED.zcf_fa_line, \" + 
    \"       zcf_fa_date = EXCLUDED.zcf_fa_date,            zcf_fa_work_center = EXCLUDED.zcf_fa_work_center, \" + 
    \"       zcf_bom_version = EXCLUDED.zcf_bom_version,    zcf_if_count = EXCLUDED.zcf_if_count, \" + 
    \"       zcf_prt = EXCLUDED.zcf_prt,                    zcf_vendor_yn = EXCLUDED.zcf_vendor_yn, \" + 
    \"       zcf_upl_to_work_center = EXCLUDED.zcf_upl_to_work_center, \" +
    \"       zcf_upl_to_line_cd = EXCLUDED.zcf_upl_to_line_cd, \" +
    \"       zcf_upl_to_style_cd = EXCLUDED.zcf_upl_to_style_cd, \" +
    \"       pidate = EXCLUDED.pidate,                      pitime = EXCLUDED.pitime, \" + 
    \"       picode = EXCLUDED.picode,                      pistat = EXCLUDED.pistat \";

// // DM-IF022 Due List - Inbound / Outbound Delivery 전송
final string SQL_DMIF022_INS = 
\"INSERT INTO mes.dmmv_sto_duelist \" + 
\"       (  ebeln, ebelp, zinnout, zscosto, vgbel, zz_seqnc, matnr, lifnr, name1, reswk, \" + 
\"          zz_farbpl, zz_fline, werks, zz_tarbpl, zz_tline, menge, meins, lfdat, uzeit, verur, \" + 
\"          maktx1, zz_style, maktx2, groes, atwrt, atwtb, zz_vbeln, zz_posnr, zz_buydt, satnr, \" +
\"          picode, pistat, pidate, pitime ) \" +
\"VALUES %s \" +
\"   ON CONFLICT (ebeln, ebelp, zinnout, zscosto, vgbel, zz_seqnc, matnr)\" + 
\"   DO UPDATE SET\" + 
\"       lifnr       = EXCLUDED.lifnr,     name1       = EXCLUDED.name1,    \" + 
\"       reswk       = EXCLUDED.reswk,     zz_farbpl   = EXCLUDED.zz_farbpl,\" + 
\"       zz_fline    = EXCLUDED.zz_fline,  werks       = EXCLUDED.werks,    \" + 
\"       zz_tarbpl   = EXCLUDED.zz_tarbpl, zz_tline    = EXCLUDED.zz_tline, \" + 
\"       menge       = EXCLUDED.menge,     meins       = EXCLUDED.meins,    \" + 
\"       lfdat       = EXCLUDED.lfdat,     uzeit       = EXCLUDED.uzeit,    \" + 
\"       verur       = EXCLUDED.verur,     maktx1      = EXCLUDED.maktx1,   \" + 
\"       zz_style    = EXCLUDED.zz_style,  maktx2      = EXCLUDED.maktx2,   \" + 
\"       groes       = EXCLUDED.groes,     atwrt       = EXCLUDED.atwrt,    \" + 
\"       atwtb       = EXCLUDED.atwtb,     zz_vbeln    = EXCLUDED.zz_vbeln, \" + 
\"       zz_posnr    = EXCLUDED.zz_posnr,  zz_buydt    = EXCLUDED.zz_buydt, \" + 
\"       satnr       = EXCLUDED.satnr,     picode      = EXCLUDED.picode,   \" + 
\"       pistat      = EXCLUDED.pistat,    pidate      = EXCLUDED.pidate,   \" +
\"       pitime      = EXCLUDED.pitime \";

// DM-IF023 Due List - SCO Outbound Delivery 전송
final string SQL_DMIF023_INS = 
\"INSERT INTO mes.dmmv_sco_duelist \" + 
\"       (  ebeln, ebelp, zinnout, zscosto, vgbel, zz_seqnc, matnr, lifnr, name1, reswk, \" + 
\"          zz_farbpl, zz_fline, werks, zz_tarbpl, zz_tline, menge, meins, lfdat, uzeit, \" + 
\"          maktx1, zz_style, maktx2, groes, atwrt, atwtb, zz_vbeln, zz_posnr, zz_buydt, satnr, \" +
\"          picode, pistat, pidate, pitime ) \" +
\"VALUES %s \" +
\"   ON CONFLICT (ebeln, ebelp, zinnout, zscosto, vgbel, zz_seqnc, matnr)\" + 
\"   DO UPDATE SET\" + 
\"       lifnr       = EXCLUDED.lifnr,     name1       = EXCLUDED.name1,    \" + 
\"       reswk       = EXCLUDED.reswk,     zz_farbpl   = EXCLUDED.zz_farbpl,\" + 
\"       zz_fline    = EXCLUDED.zz_fline,  werks       = EXCLUDED.werks,    \" + 
\"       zz_tarbpl   = EXCLUDED.zz_tarbpl, zz_tline    = EXCLUDED.zz_tline, \" + 
\"       menge       = EXCLUDED.menge,     meins       = EXCLUDED.meins,    \" + 
\"       lfdat       = EXCLUDED.lfdat,     uzeit       = EXCLUDED.uzeit,    \" + 
\"       maktx1      = EXCLUDED.maktx1,    zz_style    = EXCLUDED.zz_style, \" +
\"       maktx2      = EXCLUDED.maktx2,    groes       = EXCLUDED.groes,    \" + 
\"       atwrt       = EXCLUDED.atwrt,     atwtb       = EXCLUDED.atwtb,    \" + 
\"       zz_vbeln    = EXCLUDED.zz_vbeln,  zz_posnr    = EXCLUDED.zz_posnr, \" + 
\"       zz_buydt    = EXCLUDED.zz_buydt,  satnr       = EXCLUDED.satnr,    \" +
\"       picode      = EXCLUDED.picode,    pistat      = EXCLUDED.pistat,   \" +
\"       pidate      = EXCLUDED.pidate,    pitime      = EXCLUDED.pitime \";

// Get Product Master
final string SQL_DMIF016 = 
    \"INSERT INTO master.dmbs_product_master \" + 
    \"     ( product_cd, product_factory, product_desc, nike_category, dev_season, \" + 
    \"        dev_style, dev_year, classification, model_id, create_dttm, \" + 
    \"        update_dttm, picode, pistat, pidate, pitime ) \" + 
    \"VALUES %s \" +
    \"ON CONFLICT (product_cd) \" +
    \"DO UPDATE SET \" +
    \"   product_factory = EXCLUDED.product_factory, product_desc = EXCLUDED.product_desc, \" +
    \"   dev_season = EXCLUDED.dev_season,           dev_style = EXCLUDED.dev_style, \" +
    \"   dev_year = EXCLUDED.dev_year,               classification = EXCLUDED.classification, \" +
    \"   model_id = EXCLUDED.model_id,               create_dttm = EXCLUDED.create_dttm, \" +
    \"   update_dttm = EXCLUDED.update_dttm,         picode = EXCLUDED.picode, \" +
    \"   pistat = EXCLUDED.pistat,                   pidate = EXCLUDED.pidate, \" +
    \"   pitime = EXCLUDED.pitime \" ;

// Get Model Master
final string SQL_DMIF017 = 
    \"INSERT INTO master.dmbs_model_master \" + 
    \"     ( model_cd, model_nm, model_short_nm, model_id, use_yn, \" + 
    \"       created_dttm, update_dttm, picode, pistat, pidate, \" + 
    \"       pitime ) \" + 
    \"VALUES %s \" +
    \"ON CONFLICT (model_cd) \" +
    \"DO UPDATE SET \" +
    \"   model_nm=EXCLUDED.model_nm,         model_short_nm=EXCLUDED.model_short_nm, \" + 
    \"   model_id=EXCLUDED.model_id,         use_yn=EXCLUDED.use_yn, \" + 
    \"   created_dttm=EXCLUDED.created_dttm, update_dttm=EXCLUDED.update_dttm, \" + 
    \"   picode=EXCLUDED.picode,             pistat=EXCLUDED.pistat, \" + 
    \"   pidate=EXCLUDED.pidate,             pitime=EXCLUDED.pitime \";

// get MCS Code (plant_cd 컬럼은 default값인 'C200' 사용)
final string SQL_DMIF018 = 
    \"INSERT INTO master.dmbs_mcs_mapping \" + 
    \"       ( mcs_cd, pcx_mcs_cd, update_dt, create_dt, \" + 
    \"         picode, pidate, pitime, pistat ) \" + 
    \"VALUES ( ?, ?, CAST(? AS timestamp), CAST(? AS timestamp), ?, ?, ?, ? ) \";

// get MCS Option (plant_cd 컬럼은 default값인 'C200' 사용)
final string SQL_DMIF019 = 
    \"INSERT INTO master.dmbs_mcs_option \" +
    \"       ( mcs_option, update_dt, create_dt, \" +
    \"         picode, pidate, pitime, pistat) \" +
    \"VALUES ( ?, CAST(? AS timestamp), CAST(? AS timestamp), ?, ?, ?, ? ) \";

  
final string SQL_DMIF020_DELETE_PY = 
    \"delete from master.dmbs_machine_station_status \" +
    \"where (werks, equnr, stn_num) IN ( %s ) \";


final string SQL_DMIF020_INSERT_PY = 
    \"insert into master.dmbs_machine_station_status \" +
    \"        ( werks, arbpl, line, process, tplma, zmac, equnr, stn_num, zch01, zch02, \" +
    \"          zch03, zch04, zch05, zch06, zch07, zch08, stn_lay, zstat, picode, pidate, \" +
    \"          pitime, pistat ) \" +
    \"values %s \" ;



final string SQL_DMIF021_UPSERT =  
\"INSERT INTO master.dmbs_pfc_part_info \" +
\"       ( style_cd, part_cd, cut_part_per_h_pairs, scp_part_per_h_pairs, scp_number_of_parts, modified_on, \" +
\"         part_name, cut_layer, cut_die, cut_pfc_number, \" +
\"         picode, pistat, pidate, pitime ) \" +
\"VALUES %s \" +
\"ON CONFLICT (style_cd, part_cd) \" +
\"DO UPDATE SET \" +
\"    cut_part_per_h_pairs = EXCLUDED.cut_part_per_h_pairs, \" +
\"    scp_part_per_h_pairs = EXCLUDED.scp_part_per_h_pairs, \" +
\"    scp_number_of_parts = EXCLUDED.scp_number_of_parts, \" +
\"    modified_on = EXCLUDED.modified_on, \" +
\"    part_name = EXCLUDED.part_name, \" +
\"    cut_layer = EXCLUDED.cut_layer, \" +
\"    cut_die = EXCLUDED.cut_die, \" +
\"    cut_pfc_number = EXCLUDED.cut_pfc_number, \" +
\"    picode = EXCLUDED.picode, pidate = EXCLUDED.pidate, \"+
\"    pitime = EXCLUDED.pitime, pistat = EXCLUDED.pistat \";


final string SQL_DMIF024_GET = 
    \"SELECT defect_no as defectno, proc_type, budat, bldat, poid, apsid, matnr,  \"+
    \"       werks, lgort, umwrk, umlgo, menge, meins, stylecd, zcf_ebeln, zcf_ebelp, \"+
    \"       lifnr, xmnga, nachm, dispdat, disptim, \" +
     \"      resp_cd, resp_qty, defect_cd, defect_nm \" +   
    \"  FROM quality.dmif_scrap_return_result \"+
    \" WHERE pistat = %s \"+
    \"ORDER BY defect_no \"+
    \"LIMIT %s \";

final string SQL_DMIF024_SET = 
    \"UPDATE quality.dmif_scrap_return_result AS r\" + 
    \"   SET picode = t.picode, pistat = t.pistat, pidate = t.pidate, pitime = t.pitime \"+
    \"  FROM (VALUES %s) AS t( \" +
    \"        picode, pistat, pidate, pitime, defect_no ) \" +
    \" WHERE r.defect_no = t.defect_no \";
    


final string SQL_DMIF025_SEARCH_TYPE_1_SEL = 
    \" SELECT poid \" +
    \"       ,werks \" +
    \"       ,menge AS original_qty \" +
    \"       ,yield_qty \" +
    \"       ,meins \" +
    \"       ,order_status AS order_status \" +
    \"       ,matnr \" +
    \"       ,TO_CHAR(now(), 'YYYYMMDD') AS create_date \" +
    \"       ,TO_CHAR(now(), 'HH24MISS') AS create_time \" +
    \"       ,'DM System' create_user \" +
    \" FROM mes.dmpd_prod_order_header \" +
    \" WHERE werks = %s \" +
    \" AND order_status IN ('REL', 'PCNF') \" +
    \" AND ptype = 'F' \" + 
    \" AND podt > '20261207' \" + 
    \" AND poid NOT LIKE 'R%%' \" ;


final string SQL_DMIF025_SEARCH_TYPE_2_SEL = 
    \" SELECT poid \" +
    \"       ,werks \" +
    \"       ,menge AS original_qty \" +
    \"       ,yield_qty \" +
    \"       ,meins \" +
    \"       ,order_status AS order_status \" +
    \"       ,matnr \" +
    \"       ,TO_CHAR(now(), 'YYYYMMDD') AS create_date \" +
    \"       ,TO_CHAR(now(), 'HH24MISS') AS create_time \" +
    \"       ,'DM System' create_user \" +
    \" FROM mes.dmpd_prod_order_header \" +
    \" WHERE werks = %s \" +
    \"   AND summary_update_dt >= TO_TIMESTAMP(%s, 'YYYYMMDD') \" +
    \"   AND summary_update_dt <  TO_TIMESTAMP(%s, 'YYYYMMDD') + INTERVAL '1 day' \" +
    \"   AND ptype = 'F' \" +
    \"   AND podt > '20261207' \" + 
    \"   AND poid NOT LIKE 'R%%' \" +
    \"   AND order_status = 'CNF' \" ;


final string SQL_DMIF025_FUNC = 
\"SELECT mes.fn_pdif_post_po_yield_summary(%s::text, %s::text);\";



final string SQL_DMIF026_FUNC = 
    \"select * from shopfloor.fn_dmif_get_last_material_to_aps(%s, %s, %s);\";


final string SQL_DMIF027_SEL = 
    \" WITH param_data as ( \" +
    \" SELECT %s as werks \" +
    \" , %s as arbpl \" + 
    \" ), line_list AS ( \" + 
    \"     SELECT dfm.werks, \" + 
    \"            dfm.lvcd, \" + 
    \"            dfm.arbpl, \" + 
    \"            dfm.tplnr \" + 
    \"       FROM master.dmbs_funcloc_master dfm \" + 
    \"       INNER JOIN param_data b \" +
    \"      ON dfm.werks = case when b.werks is null then dfm.werks else b.werks end \" + 
    \"        AND dfm.level = '4' \" + 
    \"        AND dfm.arbpl = case when b.arbpl is null then dfm.arbpl else b.arbpl end \" + 
    \" ) \" + 
    \" SELECT DISTINCT ON ( \" + 
    \"            ll.werks, \" + 
    \"            ll.lvcd, \" + 
    \"            ll.arbpl, \" + 
    \"            ll.tplnr \" + 
    \"        ) \" + 
    \"        ll.werks, \" + 
    \"        ll.arbpl AS work_center,              \" + 
    \"        ll.tplnr, \" + 
    \"        dpod.material_code, \" + 
    \"        to_char(dpod.dcf_qty_update_dt, 'YYYYMMDD') AS last_date, \" + 
    \"        to_char(dpod.dcf_qty_update_dt, 'HH24MISS') AS last_time \" + 
    \"   FROM line_list ll \" + 
    \"   INNER JOIN mes.dmpd_prod_order_detail dpod \" + 
    \"     ON dpod.plant = ll.werks \" + 
    \"    AND dpod.work_center = ll.arbpl \" + 
    \"    AND dpod.zcf_line_cd = ll.lvcd \" + 
    \"    AND dpod.dcf_qty_update_dt IS NOT NULL \" + 
    \" ORDER BY ll.werks, \" + 
    \"           ll.lvcd, \" + 
    \"           ll.arbpl, \" + 
    \"           ll.tplnr, \" + 
    \"           dpod.dcf_qty_update_dt DESC \";



final string SQL_DMIF028_SEARCH_TYPE_1_SEL = 
    \" SELECT dpod.po_id AS poid \" +
    \" \t  ,dpod.plant AS plant_cd \" +
    \" \t  ,dpod.work_center AS workcenter \" +
    \" \t  ,dpod.zcf_line_cd AS line_cd \" +
    \" \t  ,dpod.zcf_work_date  AS date \" +
    \" \t  ,dpod.material_code AS material_cd \" +
    \" \t  ,SUM(CASE WHEN aps_id like %s THEN 0 ELSE dpod.dcf_good_qty END) AS aps_id_qty \" +
    \" \t  ,SUM(CASE WHEN aps_id like %s THEN dpod.dcf_good_qty ELSE 0 END) AS dm_qty \" +
    \" \t  ,dpod.unit_cd AS uom \" +
    \"   FROM mes.dmpd_prod_order_detail_temp dpod \" +
    \"  WHERE dpod.zcf_work_date = to_char(current_date, 'YYYYMMDD')  \" +
    \"  AND ( %s IS NULL OR dpod.plant = %s)  \" +
    \"  GROUP BY dpod.po_id \" +
    \" \t\t ,dpod.plant \" +
    \" \t\t ,dpod.work_center \" +
    \" \t\t ,dpod.zcf_line_cd \" +
    \" \t\t ,dpod.zcf_work_date \" +
    \" \t\t ,dpod.material_code \" +
    \" \t\t ,dpod.unit_cd \";



final string SQL_DMIF028_SEARCH_TYPE_2_SEL = 
    \" SELECT dpod.po_id AS poid \" +
    \" \t  ,dpod.plant AS plant_cd \" +
    \" \t  ,dpod.work_center AS workcenter \" +
    \" \t  ,dpod.zcf_line_cd AS line_cd \" +
    \" \t  ,dpod.zcf_work_date  AS date \" +
    \" \t  ,dpod.material_code AS material_cd \" +
    \" \t  ,SUM(CASE WHEN aps_id like %s THEN 0 ELSE dpod.dcf_good_qty END) AS aps_id_qty \" +
    \" \t  ,SUM(CASE WHEN aps_id like %s THEN dpod.dcf_good_qty ELSE 0 END) AS dm_qty \" +
    \" \t  ,dpod.unit_cd AS uom \" +
    \"   FROM mes.dmpd_prod_order_detail_temp dpod \" +
    \"  WHERE dpod.zcf_work_date between %s AND %s \" +
    \"  AND ( %s IS NULL OR dpod.plant = %s)  \" +
    \"  GROUP BY dpod.po_id \" +
    \" \t\t ,dpod.plant \" +
    \" \t\t ,dpod.work_center \" +
    \" \t\t ,dpod.zcf_line_cd \" +
    \" \t\t ,dpod.zcf_work_date \" +
    \" \t\t ,dpod.material_code \" +
    \" \t\t ,dpod.unit_cd\";

// DM-IF029 Vendor List 수신 
final string SQL_DMIF029_SET =  
\"INSERT INTO master.dmbs_vendor_list \" +
\"       ( LIFNR, NAME1, picode, pidate, pitime, pistat ) \" +
\"VALUES %s \" +
\"ON CONFLICT (LIFNR) \" +
    \"DO UPDATE SET \" +
    \"    NAME1 = EXCLUDED.NAME1,  \"+
    \"    picode = EXCLUDED.picode, pidate = EXCLUDED.pidate, \"+
    \"    pitime = EXCLUDED.pitime, pistat = EXCLUDED.pistat \";


// DF-IF030 Mold Shot Count Aggregation 송신
final string SQL_DMIF030_SEL = 
    \" SELECT plant, work_date, start_time, end_time, station_id, \" +
    \"        process, line_cd, press_cnt, \" + 
    \"        picode, pistat, pidate, pitime  \" +
    \"   FROM shopfloor.dmif_machine_count_sum \" +
    \"  WHERE pistat = ? \";
    
final string SQL_DMIF030_UP = 
    \" UPDATE shopfloor.dmif_machine_count_sum \" + 
    \"    SET picode = ?, pistat = ?, pidate = ?, pitime = ? \" + 
    \"  WHERE pistat = ? \";

final string SQL_DMIF031_GET = 
    \" SELECT werks,equnr,tplnr,down_date_fr,down_time_fr,down_date_to \" + 
    \"        , down_time_to,arbpl,create_user,create_date,create_time \" + 
    \" FROM master.dmbs_machine_down_info \" + 
    \" WHERE pistat is null or pistat = %s \";
 
final string SQL_DMIF031_INSERT = 
    \" INSERT INTO csg.dri_dm_machine_down_info \" + 
    \"     (werks,equnr,tplnr,down_date_fr,down_time_fr,down_date_to  \" + 
    \"      , down_time_to,arbpl,create_user,create_date,create_time, pistat, pidate, pitime )  \" + 
    \" VALUES %s \";


final string SQL_DMIF031_SET = 
    \" UPDATE master.dmbs_machine_down_info t \" +
    \" SET picode = %s, \" +
    \"     pistat = %s, \" +
    \"     pidate = %s, \" +
    \"     pitime = %s \" +
    \" FROM (VALUES %s) AS v(werks,equnr,tplnr,down_date_fr,down_time_fr,down_date_to,down_time_to) \" +
    \" WHERE (t.werks, t.equnr, t.tplnr, t.down_date_fr, t.down_time_fr, t.down_date_to, t.down_time_to) \" +
    \"       = (v.werks, v.equnr, v.tplnr, v.down_date_fr, v.down_time_fr, v.down_date_to, v.down_time_to) \";

final string SQL_DMIF032_SEL = 
\"\"\"
select mold_id    as MATNR
     , mold_name  as MAKTX
     , 'CH_1_MOLD_FAMILY_GROUP' as ATNAM
     , group_id   as ATWRT
     , del_flag
  from master.dmbs_mold_group_mapping
 where pistat = %s
 order by coalesce(update_dt, create_dt) asc, mold_id asc
 limit %s
\"\"\";

final string SQL_DMIF032_UPDATE = 
\"\"\"
UPDATE master.dmbs_mold_group_mapping AS t
        SET 
            pistat = v.new_pistat,
            picode = v.new_picode,
            pidate = v.new_pidate,
            pitime = v.new_pitime
        FROM (VALUES %s) AS v(
            new_pistat,
            new_picode,
            new_pidate, 
            new_pitime, 
            target_mold_id
        )
        WHERE t.mold_id = v.target_mold_id 
\"\"\";

// DM-IF033 Shortage Summary 조회 
final string SQL_DMIF033_SEL =
    \" SELECT DCF_SUM_DATE, ZCF_WORK_DATE, PO_ID, ZCF_LINE_CD, \" +
    \"        PLANT, WORK_CENTER, MATERIAL_CODE, PO_QTY, \" +
    \"        DAILY_ORDER_QTY, SHORTAGE_QTY, SHORTAGE_YIELD_QTY, REMAIN_QTY \" +
    \"   FROM MES.DMPD_SHORTAGE_SUMMARY \" +
    \"  WHERE DCF_SUM_DATE = %s \";
    
//merge 문으로 변경    
final string SQL_DMIF034_PY= 
\"\"\"
    INSERT INTO mes.dmif_erp_dispatching_station
    ( budat, shift, plant, work_center, line_cd, zmac, station_lr, station_no, station_type, mac_layer, 
      equip_id, station_id, pidate, pitime, picode, pistat)
    VALUES %s
    ON CONFLICT (budat, shift, station_id)
    DO UPDATE SET
        plant        = EXCLUDED.plant,
        work_center  = EXCLUDED.work_center,
        line_cd      = EXCLUDED.line_cd,
        zmac         = EXCLUDED.zmac,
        station_lr   = EXCLUDED.station_lr,
        station_no   = EXCLUDED.station_no,
        station_type = EXCLUDED.station_type,
        mac_layer    = EXCLUDED.mac_layer,
        equip_id     = EXCLUDED.equip_id,
        pidate       = EXCLUDED.pidate,
        pitime       = EXCLUDED.pitime,
        picode       = EXCLUDED.picode,
        pistat       = EXCLUDED.pistat
\"\"\"  ;


final string SQL_DMIF035_PY= 
\"\"\"
    INSERT INTO mes.dmif_erp_dispatching_pool
    ( dspid, dsdat, shift, apsid, material, part_material, plant, mcs, color, cycle_time, 
      psdat, uom, prod_seq, work_center, line_cd, zmac, station_lr, mold_prt, mat_size, zsseq, 
      next_dspid, part_cd, part_name, next_op, part_no, prod_order, sfsecd, sfcapa, apsqty, dsqty, 
      style_cd, fga_size, stmold, mold_tool, mold_pim, fga_date, fga_line, gender, pu_airbag_cd, pu_airbag_color, 
      pu_airbag_size, zz_count, 
      pidate, pitime, picode, pistat)
    VALUES %s  
\"\"\"  ; 

// DM-IF036 Dispatching Adjustment History 송신
final string SQL_DMIF036_SEL = 
\"\"\"
    SELECT adjid, zaseq, prod_order, apsid, dspid, dsdat,
           dtype, work_center, line_cd, zmac, station_type,
           station_no, mac_layer, shift, zsseq, next_dspid, equip_id,
           pre_work_center, pre_line_cd, pre_zmac,
           pre_station_no, pre_shift, pre_date, chg_date,
           dsqty, uom, material, mold_prt, mat_size 
      FROM mes.dmif_erp_dispatching_adjust
     WHERE pistat = ?
\"\"\"  ;

final string SQL_DMIF036_UP =
\"\"\" 
    UPDATE mes.dmif_erp_dispatching_adjust 
       SET picode = ?, pistat = ?, pidate = ?, pitime = ? 
     WHERE pistat = ? 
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