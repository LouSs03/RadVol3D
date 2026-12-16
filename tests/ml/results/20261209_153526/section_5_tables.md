# Evidencia de pruebas ml

Resultados obtenidos mediante ejecuciones reales de pytest. Cada repetición conserva su log, JUnit XML, JSON y CSV.

| Repetición | Registros | Ejecutadas | Aprobadas | Fallidas | Errores | Omitidas | Tiempo total s | Estado |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 9 | 8 | 8 | 0 | 0 | 1 | 202.680 | passed |
| 2 | 9 | 8 | 8 | 0 | 0 | 1 | 216.475 | passed |

## Repetibilidad

Estados y propiedades de los casos repetibles entre procesos: **sí**.
Las duraciones, las marcas temporales y los identificadores aleatorios de estudios no se exigen idénticos. Las propiedades numéricas publicadas por las pruebas sí se comparan. Esto no equivale a validar exactitud clínica.

## Resultados por módulo de la primera repetición

| Módulo | Aprobadas | Fallidas | Errores | Omitidas |
|---|---:|---:|---:|---:|
| tests.ml.test_current_reconstruction_models | 2 | 0 | 0 | 0 |
| tests.ml.test_en1_regression | 1 | 0 | 0 | 0 |
| tests.ml.test_en2_regression | 2 | 0 | 0 | 0 |
| tests.ml.test_example_study | 0 | 0 | 0 | 1 |
| tests.ml.test_lung_organ_mesh | 3 | 0 | 0 | 0 |

## Casos fallidos u omitidos

| Motivo registrado por pytest | Casos |
|---|---:|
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
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_gaussian] | summary_matches_exactly | True |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_gaussian] | max_rounded_confidence_difference | 0.0 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | mask_sha256 | b748b730603e68f532bb8303740922f3672d0cfcba389f3a1fa7fc62d3ce5f69 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | probability_sha256 | c772e9cbf5aec10f1941f4241a1a2b7d5393180faa1ca48fd73adc7d0caeec62 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | max_abs_difference | 4.5299530029296875e-06 |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | summary_matches_exactly | False |
| test_en2_matches_the_reference_and_the_strategy_aligns_the_summary[en2_from_en1] | max_rounded_confidence_difference | 9.999999999998899e-05 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | lung_region_purity | 0.9252505291221834 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | fraction_of_tissue_region | 0.38016554642768235 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | organ_vertices | 9752 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | input_sha256_lung_001_vol.npy | 60d4495c58c4d9cde68439ac0aaa9700598099bf8e49597c6692890c02e95f68 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | input_sha256_lung_001_angle_0.npy | 128d952604e79ea2b7af60b576f2606e85731e5294921c1fb9607e8ebb8f8761 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | input_sha256_lung_001_angle_45.npy | 86257968d35500420b7684c450300cac063a47b6f3246ccceefa28c3c0d7ad65 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | input_sha256_lung_001_angle_90.npy | dd34f221cd9247a32a0efb51ee1f232c0513d72a65a1f05b88277247c3c74b8e |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_001] | input_sha256_lung_001_angle_135.npy | ac28dc9bce9b1c4a723d280b0b9f5325ac587cce108b3dd4a58a82fc6adbcd68 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | lung_region_purity | 0.9127631192421973 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | fraction_of_tissue_region | 0.22655468382631314 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | organ_vertices | 10154 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | input_sha256_lung_003_vol.npy | a21cb7ffb6d6ee7f8732773ea911741d195ff9df64532c2c699ab1119597bcef |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | input_sha256_lung_003_angle_0.npy | e10a878cb365e5d44af404730591d045858750b78d30393589433af1a767f45d |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | input_sha256_lung_003_angle_45.npy | 254ba84aeea43909030f35e721ac727eeabed9a9ecb9c6238062553d63aebb25 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | input_sha256_lung_003_angle_90.npy | 2f027c8f9b5ae1264e61504845a0f6b557d38e3a5c2066c4cfe1efce3c8e1e26 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_003] | input_sha256_lung_003_angle_135.npy | ff238f66ccd9f870b7b6b6adedc0b91c6ca824ceff6f7a40355213fb7ad6be7a |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | lung_region_purity | 0.9082282509703049 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | fraction_of_tissue_region | 0.5265087325512249 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | organ_vertices | 12906 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | input_sha256_lung_004_vol.npy | dd94166e2d38e89d4a20125300f74c3f479a1a164e973b410f06e5ca2c380542 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | input_sha256_lung_004_angle_0.npy | aea09f88772b9853be9121f2a037fc2cb4097e06dc3fe00da79c2a18ca76077e |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | input_sha256_lung_004_angle_45.npy | 98fc6781f5af40e0fc3f11fa598a7754eb2a2b54557a2d1e7ee7f388716eb511 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | input_sha256_lung_004_angle_90.npy | 281ef6778a56ee060e7284fb8f89e4b86a5b02b9b7b40d23feebc72ec09cd576 |
| test_the_lung_mesh_of_a_real_study_is_lung_and_not_body[lung_004] | input_sha256_lung_004_angle_135.npy | 852a47e0d96e482114bf71d3c8cf50dbcd98cb68ca1ed81512c60008412e8111 |
