import { MongoClient } from 'mongodb';
import fs from 'fs';
import path from 'path';
import dns from 'dns';

// Fix Windows Node.js DNS SRV resolution issue
try {
  dns.setDefaultResultOrder('ipv4first');
  dns.setServers(['8.8.8.8', '1.1.1.1']);
} catch (e) {}

// MongoDB Atlas URI & Database name
const ATLAS_URI = process.env.MONGODB_URI || "mongodb+srv://sourabhsorkarmng19_db_user:DT0aPkmvMmUDGzwC@cluster0.0f4i8cw.mongodb.net";
const DB_NAME = "preplace_cluster_testing";

const FORMATTED_DATA_DIR = "./data/mongodb_formatted";

async function seedMongoDB() {
  console.log(`=== PlacePrep MongoDB Atlas Seeder ===`);
  console.log(`Connecting to MongoDB Atlas Cluster database: '${DB_NAME}'...`);

  const client = new MongoClient(ATLAS_URI);

  try {
    await client.connect();
    console.log(`[CONNECTED] Successfully connected to MongoDB Atlas!`);

    const db = client.db(DB_NAME);

    // 1. Read JSON files
    const companiesPath = path.join(FORMATTED_DATA_DIR, "companies.json");
    const questionsPath = path.join(FORMATTED_DATA_DIR, "questions.json");
    const experiencesPath = path.join(FORMATTED_DATA_DIR, "interview_experiences.json");

    if (!fs.existsSync(companiesPath) || !fs.existsSync(questionsPath)) {
      console.error(`[ERROR] Formatted JSON files not found in ${FORMATTED_DATA_DIR}. Please run schema formatting first.`);
      return;
    }

    const rawCompanies = JSON.parse(fs.readFileSync(companiesPath, "utf-8"));
    const rawQuestions = JSON.parse(fs.readFileSync(questionsPath, "utf-8"));
    const rawExperiences = fs.existsSync(experiencesPath) ? JSON.parse(fs.readFileSync(experiencesPath, "utf-8")) : [];

    // -------------------------------------------------------------
    // STEP 1: Seed 'companies' collection
    // -------------------------------------------------------------
    console.log(`\n--- Seeding 'companies' collection (${rawCompanies.length} documents) ---`);
    const companiesCol = db.collection("companies");
    
    // Clear previous testing data
    await companiesCol.deleteMany({});
    
    // Create Indexes
    await companiesCol.createIndex({ slug: 1 }, { unique: true });
    await companiesCol.createIndex({ name: 1 }, { unique: true });
    await companiesCol.createIndex({ category: 1 });

    const companyInsertResult = await companiesCol.insertMany(rawCompanies);
    console.log(`[SUCCESS] Inserted ${companyInsertResult.insertedCount} company documents.`);

    // Build Slug -> ObjectId Map
    const insertedCompanies = await companiesCol.find({}, { projection: { _id: 1, slug: 1 } }).toArray();
    const slugToIdMap = new Map();
    insertedCompanies.forEach(c => slugToIdMap.set(c.slug, c._id));

    // -------------------------------------------------------------
    // STEP 2: Seed 'questions' collection (linking companyId)
    // -------------------------------------------------------------
    console.log(`\n--- Seeding 'questions' collection (${rawQuestions.length} documents) ---`);
    const questionsCol = db.collection("questions");

    await questionsCol.deleteMany({});
    
    // Create Indexes according to schema.md
    await questionsCol.createIndex({ companyId: 1 });
    await questionsCol.createIndex({ companySlug: 1 });
    await questionsCol.createIndex({ roundType: 1 });
    await questionsCol.createIndex({ difficulty: 1 });

    // Link companyId from Map
    const processedQuestions = rawQuestions.map(q => ({
      ...q,
      companyId: slugToIdMap.get(q.companySlug) || null,
      createdAt: new Date()
    }));

    // Batch insertion in chunks of 1000 for high efficiency
    const CHUNK_SIZE = 1000;
    let totalQuestionsInserted = 0;

    for (let i = 0; i < processedQuestions.length; i += CHUNK_SIZE) {
      const chunk = processedQuestions.slice(i, i + CHUNK_SIZE);
      const res = await questionsCol.insertMany(chunk);
      totalQuestionsInserted += res.insertedCount;
      console.log(`  Inserted batch ${Math.floor(i / CHUNK_SIZE) + 1} (${res.insertedCount} questions)...`);
    }

    console.log(`[SUCCESS] Inserted ${totalQuestionsInserted} total question documents into 'questions' collection.`);

    // -------------------------------------------------------------
    // STEP 3: Seed 'interview_experiences' collection
    // -------------------------------------------------------------
    if (rawExperiences.length > 0) {
      console.log(`\n--- Seeding 'interview_experiences' collection (${rawExperiences.length} documents) ---`);
      const expCol = db.collection("interview_experiences");

      await expCol.deleteMany({});

      await expCol.createIndex({ companyId: 1 });
      await expCol.createIndex({ companySlug: 1 });
      await expCol.createIndex({ isVerified: 1 });

      const processedExperiences = rawExperiences.map(exp => ({
        ...exp,
        companyId: slugToIdMap.get(exp.companySlug) || null,
        interviewDate: new Date(),
        createdAt: new Date()
      }));

      const expRes = await expCol.insertMany(processedExperiences);
      console.log(`[SUCCESS] Inserted ${expRes.insertedCount} interview experience documents.`);
    }

    console.log(`\n=========================================================`);
    console.log(`  MongoDB Atlas Database '${DB_NAME}' Seeding Completed!  `);
    console.log(`=========================================================`);

  } catch (error) {
    console.error(`[SEEDED ERROR]`, error);
  } finally {
    await client.close();
    console.log(`Disconnected from MongoDB Atlas.`);
  }
}

seedMongoDB();
