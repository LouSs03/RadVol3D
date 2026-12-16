# Evidencia de pruebas ml

Resultados obtenidos mediante ejecuciones reales de pytest. Cada repetición conserva su log, JUnit XML, JSON y CSV.

| Repetición | Registros | Ejecutadas | Aprobadas | Fallidas | Errores | Omitidas | Tiempo total s | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 9 | 8 | 7 | 1 | 0 | 1 | 219.304 | failed |
| 2 | 9 | 8 | 7 | 1 | 0 | 1 | 216.391 | failed |

## Repetibilidad

Estados y propiedades de los casos repetibles entre procesos: **sí**.
Las duraciones, las marcas temporales y los identificadores aleatorios de estudios no se exigen idénticos. Las propiedades numéricas publicadas por las pruebas sí se comparan. Esto no equivale a validar exactitud clínica.

## Resultados por módulo de la primera repetición

| Módulo | Aprobadas | Fallidas | Errores | Omitidas |
|---|---:|---:|---:|---:|
| tests.ml.test_current_reconstruction_models | 2 | 0 | 0 | 0 |
| tests.ml.test_en1_regression | 1 | 0 | 0 | 0 |
| tests.ml.test_en2_regression | 1 | 1 | 0 | 0 |
| tests.ml.test_example_study | 0 | 0 | 0 | 1 |
| tests.ml.test_lung_organ_mesh | 3 | 0 | 0 | 0 |

## Casos fallidos u omitidos

| Motivo registrado por pytest | Casos |
|---|---:|
| AssertionError: assert {'study_id': ... '1.0.0', ...} == {'study_id': ... '1.0.0', ...}      Omitting 12 identical items, use -vv to show   Differing items: [+5 more lines; full report in element text] | 1 |
| Falta .env.test: copia .env.test.example y apunta a un Supabase de prueba | 1 |

## Propiedades registradas en los casos

| Caso | Propiedad | Valor |
|---|---|---|
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | max_abs_difference | 0.0 |
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | mae_one_case | 0.046205645054706396 |
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | mse_one_case | 0.008732671635351054 |
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | psnr_db_one_case | 20.588528698124648 |
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | ssim_3d_one_case | 0.6790634620332855 |
| test_luna16_v2_matches_the_prior_prediction_and_records_paired_metrics | volume_sha256 | 30050b2e46c95c0f95efeea598d4df030055a1c2bddeb123aa119b36c094adb8 |
| test_x2ct_clean_weight_reloads_produce_the_same_standard_package | weights_sha256 | 9d9241a5062f511956bcc9c36cae255506b8c40bf221739441a15630d533ed47 |
| test_x2ct_clean_weight_reloads_produce_the_same_standard_package | max_hu_difference_after_reload | 0 |
| test_x2ct_clean_weight_reloads_produce_the_same_standard_package | volume_sha256 | 930530029c8f893f7f3fdd29815bdd12506b110c3125f96f50e75c4dbe773c0e |
| test_en1_on_the_phantom_matches_the_reference | volume_sha256 | de01c90ca1ec2f63fe65107af28cdeb3bc426498ced5622c33662b4910174266 |
| test_en1_on_the_phantom_matches_the_reference | max_abs_difference | 3.159046173095703e-06 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_gaussian] | mask_sha256 | 5647f05ec18958947d32874eeb788fa396a05d0bab7c1b71f112ceb7e9b31eee |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_gaussian] | probability_sha256 | ecbef55968bfaef03bb52ce500cb94033a84b4ebacae0ec22e11873fac6daeb1 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_gaussian] | max_abs_difference | 1.0822986951097846e-10 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | mask_sha256 | b748b730603e68f532bb8303740922f3672d0cfcba389f3a1fa7fc62d3ce5f69 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | probability_sha256 | c772e9cbf5aec10f1941f4241a1a2b7d5393180faa1ca48fd73adc7d0caeec62 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | max_abs_difference | 4.5299530029296875e-06 |
