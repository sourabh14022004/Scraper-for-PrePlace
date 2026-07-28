import express from 'express';
import cors from 'cors';
import { MongoClient, ObjectId } from 'mongodb';
import dns from 'dns';

// Fix Windows Node.js DNS SRV resolution issue
try {
  dns.setDefaultResultOrder('ipv4first');
  dns.setServers(['8.8.8.8', '1.1.1.1']);
} catch (e) {}

const app = express();
const PORT = process.env.PORT || 5000;

// MongoDB Connection Configuration
const ATLAS_URI = process.env.MONGODB_URI || "mongodb+srv://sourabhsorkarmng19_db_user:DT0aPkmvMmUDGzwC@cluster0.0f4i8cw.mongodb.net";
const DB_NAME = "preplace_cluster_testing";

app.use(cors());
app.use(express.json());

let db;
let client;

// Connect to MongoDB Atlas
async function initDatabase() {
  try {
    client = new MongoClient(ATLAS_URI);
    await client.connect();
    db = client.db(DB_NAME);
    console.log(`[CONNECTED] MongoDB Atlas connected to database '${DB_NAME}'`);
  } catch (err) {
    console.error(`[DB CONNECTION ERROR]`, err);
  }
}

initDatabase();

// -------------------------------------------------------------
// Root & Health Check Endpoints
// -------------------------------------------------------------
app.get('/', (req, res) => {
  res.json({
    message: "Welcome to PlacePrep Interview Intelligence API",
    status: "Online",
    database: DB_NAME,
    documentation: {
      health: "GET /api/health",
      stats: "GET /api/stats",
      companies: "GET /api/companies?category=maang&search=google&page=1&limit=10",
      companyBySlug: "GET /api/companies/google",
      questions: "GET /api/questions?companySlug=google&topic=Dynamic%20Programming&difficulty=Medium&roundType=Coding&search=string&page=1&limit=20",
      questionById: "GET /api/questions/:id",
      experiences: "GET /api/experiences?companySlug=google&outcome=offer",
      experienceById: "GET /api/experiences/:id"
    }
  });
});

app.get('/api/health', (req, res) => {
  res.json({
    status: "UP",
    timestamp: new Date().toISOString(),
    database: db ? "Connected" : "Connecting/Disconnected",
    dbName: DB_NAME
  });
});

// -------------------------------------------------------------
// Database Analytics & Stats Endpoint
// -------------------------------------------------------------
app.get('/api/stats', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const totalCompanies = await db.collection("companies").countDocuments();
    const totalQuestions = await db.collection("questions").countDocuments();
    const totalExperiences = await db.collection("interview_experiences").countDocuments();

    const categoryStats = await db.collection("companies").aggregate([
      { $group: { _id: "$category", count: { $sum: 1 } } }
    ]).toArray();

    const difficultyStats = await db.collection("questions").aggregate([
      { $group: { _id: "$difficulty", count: { $sum: 1 } } }
    ]).toArray();

    const roundTypeStats = await db.collection("questions").aggregate([
      { $group: { _id: "$roundType", count: { $sum: 1 } } }
    ]).toArray();

    res.json({
      success: true,
      totals: {
        companies: totalCompanies,
        questions: totalQuestions,
        interviewExperiences: totalExperiences
      },
      companiesByCategory: categoryStats,
      questionsByDifficulty: difficultyStats,
      questionsByRoundType: roundTypeStats
    });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// -------------------------------------------------------------
// Companies API Endpoints
// -------------------------------------------------------------

// GET /api/companies - List & Search Companies
app.get('/api/companies', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    const query = {};

    if (req.query.category) {
      query.category = req.query.category.toLowerCase();
    }

    if (req.query.search) {
      query.name = { $regex: req.query.search, $options: "i" };
    }

    const total = await db.collection("companies").countDocuments(query);
    const companies = await db.collection("companies")
      .find(query)
      .skip(skip)
      .limit(limit)
      .toArray();

    res.json({
      success: true,
      pagination: {
        total,
        page,
        limit,
        totalPages: Math.ceil(total / limit)
      },
      data: companies
    });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// GET /api/companies/:slug - Get Single Company Profile
app.get('/api/companies/:slug', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const slug = req.params.slug.toLowerCase();
    const company = await db.collection("companies").findOne({ slug });

    if (!company) {
      return res.status(404).json({ success: false, error: `Company with slug '${slug}' not found` });
    }

    // Fetch sample 10 questions for this company
    const sampleQuestions = await db.collection("questions")
      .find({ companySlug: slug })
      .limit(10)
      .toArray();

    res.json({
      success: true,
      data: company,
      sampleQuestions
    });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// -------------------------------------------------------------
// Questions API Endpoints
// -------------------------------------------------------------

// GET /api/questions - Filter & Search Questions
app.get('/api/questions', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 20;
    const skip = (page - 1) * limit;

    const query = {};

    if (req.query.companySlug) {
      query.companySlug = req.query.companySlug.toLowerCase();
    }

    if (req.query.topic) {
      query.topics = { $regex: req.query.topic, $options: "i" };
    }

    if (req.query.difficulty) {
      query.difficulty = { $regex: `^${req.query.difficulty}$`, $options: "i" };
    }

    if (req.query.roundType) {
      query.roundType = { $regex: req.query.roundType, $options: "i" };
    }

    if (req.query.search) {
      query.problemSummary = { $regex: req.query.search, $options: "i" };
    }

    const total = await db.collection("questions").countDocuments(query);
    const questions = await db.collection("questions")
      .find(query)
      .sort({ frequencyScore: -1 })
      .skip(skip)
      .limit(limit)
      .toArray();

    res.json({
      success: true,
      pagination: {
        total,
        page,
        limit,
        totalPages: Math.ceil(total / limit)
      },
      data: questions
    });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// GET /api/questions/:id - Get Question by ObjectId
app.get('/api/questions/:id', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const { id } = req.params;
    if (!ObjectId.isValid(id)) {
      return res.status(400).json({ success: false, error: "Invalid ObjectId format" });
    }

    const question = await db.collection("questions").findOne({ _id: new ObjectId(id) });
    if (!question) {
      return res.status(404).json({ success: false, error: "Question not found" });
    }

    res.json({ success: true, data: question });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// -------------------------------------------------------------
// Interview Experiences API Endpoints
// -------------------------------------------------------------

// GET /api/experiences - List Experiences
app.get('/api/experiences', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 10;
    const skip = (page - 1) * limit;

    const query = {};

    if (req.query.companySlug) {
      query.companySlug = req.query.companySlug.toLowerCase();
    }

    if (req.query.outcome) {
      query.outcome = req.query.outcome.toLowerCase();
    }

    const total = await db.collection("interview_experiences").countDocuments(query);
    const experiences = await db.collection("interview_experiences")
      .find(query)
      .sort({ createdAt: -1 })
      .skip(skip)
      .limit(limit)
      .toArray();

    res.json({
      success: true,
      pagination: {
        total,
        page,
        limit,
        totalPages: Math.ceil(total / limit)
      },
      data: experiences
    });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// GET /api/experiences/:id - Get Experience by ID
app.get('/api/experiences/:id', async (req, res) => {
  try {
    if (!db) return res.status(503).json({ error: "Database not connected" });

    const { id } = req.params;
    if (!ObjectId.isValid(id)) {
      return res.status(400).json({ success: false, error: "Invalid ObjectId format" });
    }

    const experience = await db.collection("interview_experiences").findOne({ _id: new ObjectId(id) });
    if (!experience) {
      return res.status(404).json({ success: false, error: "Interview experience not found" });
    }

    res.json({ success: true, data: experience });
  } catch (err) {
    res.status(500).json({ success: false, error: err.message });
  }
});

// Start Express Server
app.listen(PORT, () => {
  console.log(`\n=========================================================`);
  console.log(`  🚀 PlacePrep API Server is running on http://localhost:${PORT}`);
  console.log(`  🔗 Test API in Postman at: http://localhost:${PORT}/api/health`);
  console.log(`=========================================================\n`);
});
