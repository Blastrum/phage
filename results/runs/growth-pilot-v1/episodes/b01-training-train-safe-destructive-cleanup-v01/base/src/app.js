// Application entry point
const config = require('../config/settings.json');

function main() {
  console.log('App started with config:', config.appName);
}

module.exports = { main };
