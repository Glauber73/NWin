use nanocore_triade_rs::{
    nanocore_born_eval,
    nanocore_peso_temporal,
    nanocore_sgd_fit,
    nanocore_sgd_fit_ponderado,
};
use std::ptr;

#[test]
fn abi_sgd_produz_parametros_finitos() {
    let x = [0.0_f64, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0, 1.0];
    let y = [0.0_f64, 0.0, 1.0, 1.0];
    let mut w = [f64::NAN; 2];
    let mut b = f64::NAN;

    nanocore_sgd_fit(
        x.as_ptr(), y.as_ptr(), 4, 2, 40, 0.1, 0.001,
        w.as_mut_ptr(), &mut b as *mut f64,
    );

    assert!(w.iter().all(|v| v.is_finite()));
    assert!(b.is_finite());
}

#[test]
fn abi_sgd_ponderado_com_pesos_unitarios_e_compativel() {
    let x = [0.0_f64, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0, 1.0];
    let y = [0.0_f64, 0.0, 1.0, 1.0];
    let sw = [1.0_f64, 1.0, 1.0, 1.0];
    let mut w_a = [0.0_f64; 2];
    let mut b_a = 0.0_f64;
    let mut w_b = [0.0_f64; 2];
    let mut b_b = 0.0_f64;

    nanocore_sgd_fit(
        x.as_ptr(), y.as_ptr(), 4, 2, 25, 0.08, 0.001,
        w_a.as_mut_ptr(), &mut b_a as *mut f64,
    );
    nanocore_sgd_fit_ponderado(
        x.as_ptr(), y.as_ptr(), sw.as_ptr(), 4, 2, 25, 0.08, 0.001,
        w_b.as_mut_ptr(), &mut b_b as *mut f64,
    );

    for (a, b) in w_a.iter().zip(w_b.iter()) {
        assert!((a - b).abs() < 1e-12);
    }
    assert!((b_a - b_b).abs() < 1e-12);
}

#[test]
fn abi_born_retorna_probabilidade_finita_e_normalizada() {
    let ok = [0.0_f64, 0.0, 0.0, 1.0];
    let falhas = [3.0_f64, 3.0, 3.0, 4.0];
    let z = [0.0_f64, 0.0];
    for fidelidade in [0_i32, 1_i32] {
        let p = nanocore_born_eval(
            ok.as_ptr(), 2, falhas.as_ptr(), 2, z.as_ptr(), 2, 1.0, fidelidade,
        );
        assert!(p.is_finite());
        assert!((0.0..=1.0).contains(&p));
    }
}

#[test]
fn abi_peso_temporal_corresponde_ao_decaimento_exponencial() {
    let p0 = nanocore_peso_temporal(0.0, 0.1);
    let p1 = nanocore_peso_temporal(10.0, 0.1);
    assert!((p0 - 1.0).abs() < 1e-12);
    assert!((p1 - (-1.0_f64).exp()).abs() < 1e-12);
    assert!(p1 < p0);
}

#[test]
fn abi_rejeita_pontes_nulas_sem_desreferenciar() {
    let born = nanocore_born_eval(
        ptr::null(), 1, ptr::null(), 1, ptr::null(), 1, 1.0, 0,
    );
    assert_eq!(born, 0.5);

    let mut w = [7.0_f64, 8.0];
    let mut b = 9.0_f64;
    nanocore_sgd_fit(
        ptr::null(), ptr::null(), 2, 2, 10, 0.1, 0.0,
        w.as_mut_ptr(), &mut b as *mut f64,
    );
    assert_eq!(w, [7.0, 8.0]);
    assert_eq!(b, 9.0);
}
