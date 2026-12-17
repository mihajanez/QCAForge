use vergen_gitcl::{BuildBuilder, CargoBuilder, Emitter, GitclBuilder};

/// Commit of QCACore (the `qca-core` crate of QCASim) recorded in the
/// workspace lock file, e.g. "9d55369". QCAForge follows the master branch of
/// QCASim, so the crate version alone does not identify the simulation core.
fn qca_core_commit() -> String {
    let lock = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("..")
        .join("Cargo.lock");
    println!("cargo:rerun-if-changed={}", lock.display());
    let Ok(text) = std::fs::read_to_string(&lock) else {
        return String::new();
    };
    let mut in_qca_core = false;
    for line in text.lines() {
        if line == "[[package]]" {
            in_qca_core = false;
        } else if line == "name = \"qca-core\"" {
            in_qca_core = true;
        } else if in_qca_core && line.starts_with("source = ") {
            return line
                .rsplit_once('#')
                .map(|(_, sha)| sha.trim_end_matches('"').chars().take(7).collect())
                .unwrap_or_default();
        }
    }
    String::new()
}

fn main() {
    let build = BuildBuilder::default()
        .build_timestamp(true)
        .build()
        .unwrap();
    let gitcl = GitclBuilder::default()
        .branch(true)
        .sha(true)
        .describe(true, false, None)
        .build()
        .unwrap();
    let cargo = CargoBuilder::default().debug(true).build().unwrap();

    Emitter::default()
        .add_instructions(&build)
        .unwrap()
        .add_instructions(&gitcl)
        .unwrap()
        .add_instructions(&cargo)
        .unwrap()
        .emit()
        .unwrap();
    println!("cargo:rustc-env=QCA_CORE_COMMIT={}", qca_core_commit());
    tauri_build::build()
}
