use std::{fs::File, io::Read};

#[tauri::command]
pub fn load_design_file(filename: String) -> Result<String, String> {
    let file = File::open(filename).map_err(|_err| "File cannot be opened")?;
    let mut buf_reader = std::io::BufReader::new(file);
    let mut file_contents = String::new();
    buf_reader
        .read_to_string(&mut file_contents)
        .map_err(|_err| "Failed to read file contents")?;
    Ok(file_contents)
}

#[tauri::command]
pub fn save_design_file(filename: String, serialized_design: String) -> Result<(), String> {
    let mut file = File::create(filename).map_err(|_err| "Failed to create file")?;
    std::io::Write::write_all(&mut file, serialized_design.as_bytes())
        .map_err(|_err| "Failed to write to file")?;
    Ok(())
}

#[derive(serde::Serialize)]
pub struct QCADesignerImportResult {
    /// The design as QCAForge stores it in a .qcd file (JSON).
    design: String,
    warnings: Vec<String>,
}

/// Reads a QCADesigner / QCADesigner-E design file (.qca).
#[tauri::command]
pub fn import_qcadesigner_file(filename: String) -> Result<QCADesignerImportResult, String> {
    let contents = std::fs::read(&filename).map_err(|e| format!("File cannot be opened: {}", e))?;
    // QCADesigner writes Latin-1 labels on some platforms.
    let text = String::from_utf8(contents.clone())
        .unwrap_or_else(|_| contents.iter().map(|b| *b as char).collect());
    let import = qca_core::design::qcadesigner::import_qcadesigner(&text)?;
    let value = qca_core::design::qcadesigner::design_to_qcaforge_value(&import.design)?;
    Ok(QCADesignerImportResult {
        design: value.to_string(),
        warnings: import.warnings,
    })
}

/// Writes a design as a QCADesigner design file (.qca); returns notes on
/// what could not be carried over.
#[tauri::command]
pub fn export_qcadesigner_file(
    filename: String,
    qca_design: qca_core::design::file::QCADesign,
) -> Result<Vec<String>, String> {
    let export = qca_core::design::qcadesigner::export_qcadesigner(&qca_design)?;
    std::fs::write(&filename, export.contents)
        .map_err(|e| format!("Failed to write file: {}", e))?;
    Ok(export.warnings)
}

/// Design rule check of a design (overlapping, undrivable or wrongly
/// clocked cells, inputs and outputs), sorted by severity.
#[tauri::command]
pub fn check_design(
    qca_design: qca_core::design::file::QCADesign,
) -> Vec<qca_core::design::check::DesignIssue> {
    qca_core::design::check::check_design(&qca_design)
}
