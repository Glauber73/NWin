//! [Camada Nativa/Rust-C] Biblioteca C-ABI em Rust (#[no_mangle] extern 'C') exposta para nanocore.ponte_rust.
//! Ponte C-ABI (#[no_mangle] extern "C") para uso híbrido pelo Python via ctypes.
pub mod caderno;
pub mod neuronio;

use crate::caderno::peso_temporal;
use crate::neuronio::{fidelidade_quantica_prever, orbital_born_prever, treinar_sgd};

#[no_mangle]
pub extern "C" fn nanocore_sgd_fit(
    x_flat: *const f64,
    y_ptr: *const f64,
    n: usize,
    d: usize,
    epocas: usize,
    taxa: f64,
    l2: f64,
    out_w: *mut f64,
    out_b: *mut f64,
) {
    if x_flat.is_null() || y_ptr.is_null() || out_w.is_null() || out_b.is_null() || n == 0 || d == 0 {
        return;
    }
    let x_slice = unsafe { std::slice::from_raw_parts(x_flat, n * d) };
    let y = unsafe { std::slice::from_raw_parts(y_ptr, n) };
    let x: Vec<Vec<f64>> = x_slice.chunks_exact(d).map(|c| c.to_vec()).collect();
    let sw = vec![1.0; n];
    let modelo = treinar_sgd(&x, y, &sw, epocas, taxa, l2);
    unsafe {
        std::ptr::copy_nonoverlapping(modelo.w.as_ptr(), out_w, d);
        *out_b = modelo.b;
    }
}

#[no_mangle]
pub extern "C" fn nanocore_sgd_fit_ponderado(
    x_flat: *const f64,
    y_ptr: *const f64,
    sw_ptr: *const f64,
    n: usize,
    d: usize,
    epocas: usize,
    taxa: f64,
    l2: f64,
    out_w: *mut f64,
    out_b: *mut f64,
) {
    if x_flat.is_null() || y_ptr.is_null() || out_w.is_null() || out_b.is_null() || n == 0 || d == 0 {
        return;
    }
    let x_slice = unsafe { std::slice::from_raw_parts(x_flat, n * d) };
    let y = unsafe { std::slice::from_raw_parts(y_ptr, n) };
    let sw = if sw_ptr.is_null() {
        vec![1.0; n]
    } else {
        unsafe { std::slice::from_raw_parts(sw_ptr, n) }.to_vec()
    };
    let x: Vec<Vec<f64>> = x_slice.chunks_exact(d).map(|c| c.to_vec()).collect();
    let modelo = treinar_sgd(&x, y, &sw, epocas, taxa, l2);
    unsafe {
        std::ptr::copy_nonoverlapping(modelo.w.as_ptr(), out_w, d);
        *out_b = modelo.b;
    }
}

#[no_mangle]
pub extern "C" fn nanocore_born_eval(
    c_ok_flat: *const f64,
    k_ok: usize,
    c_fl_flat: *const f64,
    k_fl: usize,
    z_ptr: *const f64,
    d: usize,
    sigma: f64,
    usar_fidelidade: i32,
) -> f64 {
    if c_ok_flat.is_null() || c_fl_flat.is_null() || z_ptr.is_null() || d == 0 {
        return 0.5;
    }
    let c_ok: Vec<Vec<f64>> = unsafe { std::slice::from_raw_parts(c_ok_flat, k_ok * d) }.chunks_exact(d).map(|c| c.to_vec()).collect();
    let c_fl: Vec<Vec<f64>> = unsafe { std::slice::from_raw_parts(c_fl_flat, k_fl * d) }.chunks_exact(d).map(|c| c.to_vec()).collect();
    let z = unsafe { std::slice::from_raw_parts(z_ptr, d) };
    if usar_fidelidade != 0 {
        fidelidade_quantica_prever(&c_ok, &c_fl, z)
    } else {
        orbital_born_prever(&c_ok, &c_fl, sigma, z)
    }
}

#[no_mangle]
pub extern "C" fn nanocore_peso_temporal(idade_rel: f64, decaimento: f64) -> f64 {
    peso_temporal(idade_rel, decaimento)
}
