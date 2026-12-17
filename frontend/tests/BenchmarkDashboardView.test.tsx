import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import BenchmarkDashboardView from "@/components/BenchmarkDashboardView";

describe("BenchmarkDashboardView", () => {
  it("renders CSR mode summary and categories", () => {
    render(
      <BenchmarkDashboardView
        mode="CSR"
        data={{
          total_expense: "25000.00",
          transaction_count: 2,
          average_expense: "12500.00",
          category_count: 1,
          categories: [
            {
              category_name: "Makanan dan Minuman",
              transaction_count: 2,
              total_amount: "25000.00",
            },
          ],
        }}
      />
    );

    expect(screen.getByText("Dashboard Perbandingan (CSR)")).toBeInTheDocument();
    expect(screen.getByText("Mode: CSR")).toBeInTheDocument();
    expect(screen.getByText("Makanan dan Minuman (2x)")).toBeInTheDocument();
  });
});
