# Evidencia de pruebas integration

Resultados obtenidos mediante ejecuciones reales de pytest. Cada repetición conserva su log, JUnit XML, JSON y CSV.

| Repetición | Registros | Ejecutadas | Aprobadas | Fallidas | Errores | Omitidas | Tiempo total s | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 44 | 9 | 9 | 0 | 0 | 35 | 32.404 | passed |
| 2 | 44 | 9 | 9 | 0 | 0 | 35 | 25.980 | passed |

## Repetibilidad

Estados y propiedades de los casos repetibles entre procesos: **sí**.
Las duraciones, las marcas temporales y los identificadores aleatorios de estudios no se exigen idénticos. Las propiedades numéricas publicadas por las pruebas sí se comparan. Esto no equivale a validar exactitud clínica.

## Resultados por módulo de la primera repetición

| Módulo | Aprobadas | Fallidas | Errores | Omitidas |
|---|---:|---:|---:|---:|
| tests.integration.persistence.test_processing_progress_integration | 0 | 0 | 0 | 6 |
| tests.integration.persistence.test_result_storage_integration | 0 | 0 | 0 | 6 |
| tests.integration.persistence.test_startup_failures_integration | 4 | 0 | 0 | 0 |
| tests.integration.persistence.test_study_history_integration | 0 | 0 | 0 | 3 |
| tests.integration.persistence.test_study_lifecycle_integration | 0 | 0 | 0 | 5 |
| tests.integration.persistence.test_study_registration_integration | 0 | 0 | 0 | 5 |
| tests.integration.services.test_delete_study_integration | 0 | 0 | 0 | 4 |
| tests.integration.services.test_local_pipeline_artifacts | 5 | 0 | 0 | 0 |
| tests.integration.services.test_organ_mesh_regeneration_integration | 0 | 0 | 0 | 1 |
| tests.integration.services.test_pipeline_failures_integration | 0 | 0 | 0 | 3 |
| tests.integration.services.test_pipeline_integration | 0 | 0 | 0 | 2 |

## Casos fallidos u omitidos

| Motivo registrado por pytest | Casos |
|---|---:|
| Falta .env.test: copia .env.test.example y apunta a un Supabase de prueba | 35 |

## Propiedades registradas en los casos

| Caso | Propiedad | Valor |
|---|---|---|
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-ordered_files] | organ_vertices | 5784 |
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-ordered_files] | tumor_vertices | 0 |
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-ordered_files] | completed_stages | 4 |
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-reversed_files] | organ_vertices | 5784 |
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-reversed_files] | tumor_vertices | 0 |
| test_loader_pipeline_and_real_glb_export_work_together[without_lesion-reversed_files] | completed_stages | 4 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-ordered_files] | organ_vertices | 5784 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-ordered_files] | tumor_vertices | 440 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-ordered_files] | completed_stages | 4 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-reversed_files] | organ_vertices | 5784 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-reversed_files] | tumor_vertices | 440 |
| test_loader_pipeline_and_real_glb_export_work_together[with_lesion-reversed_files] | completed_stages | 4 |
