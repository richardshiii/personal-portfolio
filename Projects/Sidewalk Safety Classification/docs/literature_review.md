# Literature Survey

Research related to classifying sidewalk condition from images, grouped by theme. Each entry ends with a note on how it relates to this project.

## Sidewalk accessibility and condition

1. **Weld, G., Jang, E., Li, A., Zeng, A., Heimerl, K., & Froehlich, J. E. (2019).** *Deep Learning for Automatically Detecting Sidewalk Accessibility Problems Using Streetscape Imagery.* ASSETS '19 (Best Student Paper). https://www.sigaccess.org/2019/11/2019-best-student-paper/
   The first deep learning study on the Project Sidewalk dataset (300k+ crowdsourced labels on Google Street View panoramas). It both validates crowd labels and detects problems such as surface damage and obstacles. It is the closest prior work to this project's goal of helping people with mobility impairments.

2. **Froehlich, J. E. (2021).** *Combining Crowdsourcing and Machine Learning to Collect Sidewalk Accessibility Data at Scale.* PacTrans Final Report, University of Washington. http://hdl.handle.net/1773/47853
   Describes Project Sidewalk's 18-month Washington, D.C. deployment (200k+ labels, about 3,000 miles audited) and its deep learning sidewalk-quality models, including a discussion of bias in automated assessment.

3. **Froehlich, J. E., et al. (2022).** *Towards Global-Scale Crowd+AI Techniques to Map and Assess Sidewalks for People with Disabilities.* arXiv:2206.13677. https://arxiv.org/abs/2206.13677
   A roadmap that combines sidewalk mapping, surface classification and accessibility assessment, and a good overview of the field.

4. **Liu, X., Wu, K., Kulkarni, M., Saugstad, M., Rapo, P., Freiburger, J., Hosseini, M., Li, C., & Froehlich, J. E. (2024).** *Towards Fine-Grained Sidewalk Accessibility Assessment with Deep Learning: Initial Benchmarks and an Open Dataset.* ASSETS '24. https://makeabilitylab.cs.washington.edu/media/publications/Liu_TowardsFineGrainedSidewalkAccessibilityAssessmentWithDeepLearningInitialBenchmarksAndAnOpenDataset_ASSETS2024.pdf
   Classifies 33 fine-grained sidewalk conditions (cracks, height differences, bumpy, brick/cobblestone, etc.) in cropped street-level images. It finds that some conditions can be detected with high precision and recall while others remain hard. This is a useful benchmark for what to expect when moving beyond two classes.

5. **Yoon, H.-Y., Kim, J.-H., & Jeong, J.-W. (2022).** *Classification of the Sidewalk Condition Using Self-Supervised Transfer Learning for Wheelchair Safety Driving.* Sensors 22(1), 380. https://doi.org/10.3390/s22010380
   CNNs with transfer learning classify sidewalk condition for wheelchair users from depth and infrared images. It supports this project's choice to start from ImageNet-pretrained features when labeled data is limited.

6. **Hosseini, M., Miranda, F., Lin, J., & Silva, C. T. (2022).** *CitySurfaces: City-Scale Semantic Segmentation of Sidewalk Materials.* Sustainable Cities and Society 79, 103630. https://doi.org/10.1016/j.scs.2021.103630
   Uses active learning and semantic segmentation to map sidewalk materials (brick, concrete, asphalt) from street-level images, trained on New York City and **Boston**. Material is a confounder in this project: Boston has a lot of brick, and a fresh asphalt patch on brick is a strong "repaired" cue.

## Road and pavement damage detection

7. **Zhang, L., Yang, F., Zhang, Y. D., & Zhu, Y. J. (2016).** *Road Crack Detection Using Deep Convolutional Neural Network.* IEEE ICIP 2016, pp. 3708–3712. https://ieeexplore.ieee.org/document/7533052
   An early demonstration that a CNN trained on smartphone image patches outperforms hand-crafted features for crack detection.

8. **Maeda, H., Sekimoto, Y., Seto, T., Kashiyama, T., & Omata, H. (2018).** *Road Damage Detection and Classification Using Deep Neural Networks with Smartphone Images.* Computer-Aided Civil and Infrastructure Engineering 33(12), 1127–1141. https://doi.org/10.1111/mice.12387
   Released a 9,053-image smartphone road-damage dataset with eight damage types and trained object detectors on it. Like the 311 photos here, its images vary widely in weather and lighting.

9. **Fan, Z., Wu, Y., Lu, J., & Li, W. (2018).** *Automatic Pavement Crack Detection Based on Structured Prediction with the Convolutional Neural Network.* arXiv:1802.02208. https://arxiv.org/abs/1802.02208
   Pixel-level crack detection that frames the problem as multi-label prediction on patches and addresses class imbalance (crack pixels are rare).

10. **Fan, Z., et al. (2020).** *Ensemble of Deep Convolutional Neural Networks for Automatic Pavement Crack Detection and Measurement.* Coatings 10(2), 152. https://arxiv.org/abs/2002.03241
    Combines several CNNs by probability fusion to detect cracks and measure their width and length. This points to segmentation as a next step after image-level classification.

## Methods used in this project

11. **Tan, M., & Le, Q. V. (2019).** *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks.* ICML 2019. https://arxiv.org/abs/1905.11946
    The backbone of the best model here, chosen for its high accuracy per parameter, which makes fine-tuning possible on a CPU.

12. **Yosinski, J., Clune, J., Bengio, Y., & Lipson, H. (2014).** *How Transferable Are Features in Deep Neural Networks?* NeurIPS 2014. https://arxiv.org/abs/1411.1792
    Shows that early CNN layers learn general features that transfer across tasks, which is the reasoning behind fine-tuning an ImageNet model on 1,700 sidewalk photos.

13. **Geirhos, R., Jacobsen, J.-H., Michaelis, C., Zemel, R., Brendel, W., Bethge, M., & Wichmann, F. A. (2020).** *Shortcut Learning in Deep Neural Networks.* Nature Machine Intelligence 2, 665–673. https://arxiv.org/abs/2004.07780
    Explains how models can exploit unintended cues. That motivates the resolution check and the duplicate-aware, case-level split in notebook 01.

14. **Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017).** *Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization.* ICCV 2017. https://arxiv.org/abs/1610.02391
    The method used in notebook 03 to see which part of each misclassified photo drove the prediction.

## Data source

15. **City of Boston.** *311 Service Requests.* Analyze Boston open data portal. https://data.boston.gov/dataset/311-service-requests
    The sidewalk photos come from 311 cases: the resident's submitted photo (`reported`) and the city crew's closing photo (`closed`).
