//! [Camada Nativa/Rust-C] Binário CLI auxiliar do núcleo Rust para testes e benchmarks locais.
mod energia;
mod neuronio;

use std::time::Instant;

fn main() {
    let x: Vec<Vec<f64>> = (0..344)
        .map(|i| vec![(i % 2) as f64, ((i + 1) % 2) as f64, (i % 3 == 0) as u8 as f64, 0.2, 0.8, 0.1, 0.0, 0.5, 0.3, 0.4])
        .collect();
    let y: Vec<f64> = (0..344).map(|i| if i % 2 == 0 { 1.0 } else { 0.0 }).collect();
    let sw = vec![1.0; 344];

    let t0 = Instant::now();
    let mod_lin = neuronio::treinar_sgd(&x, &y, &sw, 400, 0.35, 0.05);
    let p_born = neuronio::orbital_born_prever(&x[0..4], &x[4..8], 4.0, &x[0]);
    let p_fid = neuronio::fidelidade_quantica_prever(&x[0..4], &x[4..8], &x[0]);
    let probs = energia::distribuicao_boltzmann(&[0.5, 1.2, 2.0], 1.0);
    let h = energia::entropia_normalizada(&probs);
    let dt = t0.elapsed().as_secs_f64() * 1000.0;

    println!(
        "Rust (-O3): {:.3} ms | bias={:.4} | born={:.4} | fid={:.4} | H={:.4}",
        dt, mod_lin.b, p_born, p_fid, h
    );
}
