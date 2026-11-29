const { Builder, By, until } = require("selenium-webdriver");
const assert = require("node:assert/strict");

(async function studentFlow() {
  const driver = await new Builder().forBrowser("chrome").build();
  try {
    await driver.get("http://127.0.0.1:5000/register");
    await driver.findElement(By.id("username")).sendKeys("sqe_user_" + Date.now());
    await driver.findElement(By.id("password")).sendKeys("test1234");
    await driver.findElement(By.id("register-button")).click();
    await driver.wait(until.urlContains("/students"), 5000);

    // Positive: add a student.
    await driver.findElement(By.name("reg_no")).sendKeys("SEL-001");
    await driver.findElement(By.name("name")).sendKeys("Selenium Student");
    await driver.findElement(By.name("email")).sendKeys("selenium@example.com");
    await driver.findElement(By.name("department")).sendKeys("Computing");
    await driver.findElement(By.id("add-button")).click();
    await driver.wait(until.elementLocated(By.xpath("//*[contains(text(),'Selenium Student')]")), 5000);

    // Positive: search for the created student.
    await driver.findElement(By.id("search")).sendKeys("SEL-001");
    await driver.findElement(By.id("search-button")).click();
    await driver.wait(until.elementLocated(By.xpath("//*[contains(text(),'SEL-001')]")), 5000);
    console.log("PASS: registration, add student and search");
  } catch (err) {
    await driver.takeScreenshot().then(data => require("fs").writeFileSync("failure.png", data, "base64"));
    console.error("FAIL:", err);
    process.exitCode = 1;
  } finally {
    await driver.quit();
  }
})();
