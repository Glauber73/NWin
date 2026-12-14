//! [Camada Nativa/Rust-C] Núcleo estatístico em Rust (SGD, Born e regressão logística) espelhando neuronio.py.
//! Núcleo estatístico e quântico-orbital da IA Tríade (SGD + Born + Fidelidade Quântica).

#[inline]
pub fn sigmoide(z: f64) -> f64 {
    let zc = z.clamp(-30.0, 30.0);
    if zc >= 0.0 {
        1.0 / (1.0 + (-zc).exp())
    } else {
        let e = zc.exp();
        e / (1.0 + e)
    }
}

pub struct ModeloLinear {
    pub w: Vec<f64>,
    pub b: f64,
}

pub fn treinar_sgd(x: &[Vec<f64>], y: &[f64], sw: &[f64], epocas: usize, taxa: f64, l2: f64) -> ModeloLinear {
    let n = x.len();
    let d = if n > 0 { x[0].len() } else { 0 };
    let mut w = vec![0.0; d];
    let mut b = 0.0;
    for ep in 0..epocas {
        let mut ordem: Vec<usize> = (0..n).collect();
        ordem.sort_by_key(|&i| (i as u64).wrapping_mul(2654435761).wrapping_add((ep as u64).wrapping_mul(40503)) & 0xFFFF_FFFF);
        for i in ordem {
            let xi = &x[i];
            let z: f64 = b + w.iter().zip(xi.iter()).map(|(wj, xij)| wj * xij).sum::<f64>();
            let wi = *sw.get(i).unwrap_or(&1.0);
            let err = (sigmoide(z) - y[i]) * wi;
            for j in 0..d {
                w[j] -= taxa * (err * xi[j] + l2 * w[j]);
            }
            b -= taxa * err;
        }
    }
    ModeloLinear { w, b }
}

pub fn orbital_born_prever(c_ok: &[Vec<f64>], c_fail: &[Vec<f64>], sigma: f64, z: &[f64]) -> f64 {
    if c_ok.is_empty() || c_fail.is_empty() {
        return 0.5;
    }
    let s2 = (2.0 * sigma * sigma).max(1e-6);
    let psi = |centros: &[Vec<f64>]| -> f64 {
        let tot: f64 = centros
            .iter()
            .map(|c| {
                let d2: f64 = z.iter().zip(c.iter()).map(|(a, b)| (a - b) * (a - b)).sum();
                (-(d2 / s2).min(50.0)).exp()
            })
            .sum();
        tot / centros.len() as f64
    };
    let p1 = psi(c_ok).powi(2);
    let p0 = psi(c_fail).powi(2);
    let den = p1 + p0;
    if den > 1e-12 { p1 / den } else { 0.5 }
}

pub fn fidelidade_quantica_prever(c_ok: &[Vec<f64>], c_fail: &[Vec<f64>], z: &[f64]) -> f64 {
    let nz = z.iter().map(|v| v * v).sum::<f64>().sqrt();
    if nz <= 1e-12 || c_ok.is_empty() || c_fail.is_empty() {
        return 0.5;
    }
    let phi_z: Vec<f64> = z.iter().map(|v| v / nz).collect();
    let fid = |centros: &[Vec<f64>]| -> f64 {
        let tot: f64 = centros
            .iter()
            .filter_map(|c| {
                let nc = c.iter().map(|v| v * v).sum::<f64>().sqrt();
                if nc <= 1e-12 {
                    return None;
                }
                let ov: f64 = phi_z.iter().zip(c.iter()).map(|(a, b)| a * (b / nc)).sum();
                Some(ov * ov)
            })
            .sum();
        tot / centros.len().max(1) as f64
    };
    let p1 = fid(c_ok);
    let p0 = fid(c_fail);
    let den = p1 + p0;
    if den > 1e-12 { p1 / den } else { 0.5 }
}
