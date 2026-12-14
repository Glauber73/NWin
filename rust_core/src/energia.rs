//! [Camada Nativa/Rust-C] Motor energético em Rust (Boltzmann, Entropia, HSAB e LCAO) espelhando energia.py.
//! Motor energético da IA Tríade: Distribuição de Boltzmann e Entropia de Shannon normalizada.

#[derive(Clone, Debug)]
pub struct PesosEnergia {
    pub risco: f64,
    pub deps: f64,
    pub config: f64,
    pub incompat: f64,
}

impl Default for PesosEnergia {
    fn default() -> Self {
        Self { risco: 1.0, deps: 0.6, config: 0.25, incompat: 1.2 }
    }
}

pub fn calcular_energia(risco: f64, deps_faltantes: f64, custo_config: f64, incompat: f64, p: &PesosEnergia) -> f64 {
    p.risco * risco + p.deps * deps_faltantes + p.config * custo_config + p.incompat * incompat
}

pub fn distribuicao_boltzmann(energias: &[f64], beta: f64) -> Vec<f64> {
    if energias.is_empty() {
        return Vec::new();
    }
    let b = beta.max(1e-6);
    let vals: Vec<f64> = energias.iter().map(|&e| -b * e).collect();
    let max_v = vals.iter().copied().fold(f64::NEG_INFINITY, f64::max);
    let exps: Vec<f64> = vals.iter().map(|&v| (v - max_v).max(-50.0).exp()).collect();
    let z: f64 = exps.iter().sum::<f64>().max(1e-12);
    exps.into_iter().map(|v| v / z).collect()
}

pub fn entropia_normalizada(probs: &[f64]) -> f64 {
    let n = probs.len();
    if n <= 1 {
        return 0.0;
    }
    let den = (n as f64).ln();
    if den <= 0.0 {
        return 0.0;
    }
    let h: f64 = probs
        .iter()
        .filter(|&&p| p > 1e-12)
        .map(|&p| -p * p.ln())
        .sum();
    (h / den).clamp(0.0, 1.0)
}
