// Display helpers shared by both apps.

export const FIELD_LABELS = {
  borrower_name: "Borrower Name",
  loan_amount: "Loan Amount",
  interest_rate: "Interest Rate",
  term_months: "Term (months)",
  property_address: "Property Address",
  loan_type: "Loan Type",
  closing_date: "Closing Date",
};

export function formatValue(field, value) {
  if (value === null || value === undefined || value === "") return "— missing —";
  if (field === "loan_amount") return "$" + Number(value).toLocaleString();
  if (field === "interest_rate") return value + "%";
  return String(value);
}

export function formatDate(isoString) {
  return new Date(isoString).toLocaleDateString();
}
