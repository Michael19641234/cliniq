const { h1, body, pageBreak, AlignmentType } = require("./styles");

function hanging(text) {
  return body(text, { align: AlignmentType.LEFT, indent: { left: 460, hanging: 460 }, spacing: { after: 220 } });
}

function references() {
  return [
    h1("References"),

    hanging("Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785–794."),
    hanging("HL7 International. (2019). FHIR Release 4 (R4): Fast Healthcare Interoperability Resources Specification. Health Level Seven International."),
    hanging("Lundberg, S. M., & Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. Advances in Neural Information Processing Systems (NeurIPS), 30, 4765–4774."),
    hanging("Sutton, R. T., Pincock, D., Baumgart, D. C., Sadowski, D. C., Fedorak, R. N., & Kroeker, K. I. (2020). An Overview of Clinical Decision Support Systems: Benefits, Risks, and Strategies for Success. npj Digital Medicine, 3(17)."),
    hanging("Tonekaboni, S., Joshi, S., McCradden, M. D., & Goldenberg, A. (2019). What Clinicians Want: Contextualizing Explainable Machine Learning for Clinical End Use. Proceedings of Machine Learning for Healthcare (MLHC)."),
    hanging("UNICEF. (2025). Pneumonia and Child Mortality in Sub-Saharan Africa. United Nations Children's Fund."),
    hanging("World Health Organization. (2018). Typhoid Vaccines: WHO Position Paper. Weekly Epidemiological Record, 93(13), 153–172."),
    hanging("World Health Organization. (2021). Global Strategy on Digital Health 2020–2025. World Health Organization."),
    hanging("World Health Organization. (2022). Cholera – Global Situation. Disease Outbreak News. World Health Organization."),
    hanging("World Health Organization. (2023). World Malaria Report 2023. World Health Organization."),

    pageBreak(),
  ];
}

module.exports = { references };
