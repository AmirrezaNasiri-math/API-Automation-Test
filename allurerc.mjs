import { defineConfig } from "allure";

export default defineConfig({
  name: "Slice 0 Standalone COM",
  output: "./allure-report",
  plugins: {
    awesome: {
      options: {
        singleFile: true,
        reportLanguage: "en",
      },
    },
  },
});
