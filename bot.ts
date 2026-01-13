import { Client, LocalAuth, Message } from "whatsapp-web.js";
import qrcode from "qrcode-terminal";
import OpenAI from "openai";

// Initialize OpenAI
const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

// Initialize WhatsApp client
const client = new Client({ authStrategy: new LocalAuth(), puppeteer: { headless: true } });

client.on("qr", qr => qrcode.generate(qr, { small: true }));
client.on("ready", () => console.log("WhatsApp bot is ready!"));


client.on("message", async (message: Message) => {
  const text = message.body.toLowerCase();

  if (text.includes("book")) {
    
    message.reply("Sure! Please provide your check-in and check-out dates.");
    return;
  }

  const gptReply = await openai.chat.completions.create({
    model: "gpt-3.5-turbo",
    messages: [{ role: "user", content: message.body }]
  });

  await message.reply(gptReply.choices[0].message?.content || "Sorry, I didn't understand.");
});

client.initialize();
