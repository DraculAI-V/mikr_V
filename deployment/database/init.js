print("🚀 Starting MongoDB initialization...");
try {
    // Connect to the "admin" database to create the admin user
    db = db.getSiblingDB("admin");
    if (db.system.users.find({ user: "adminUser" }).count() === 0) {
        db.createUser({
            user: _getEnv("MONGO_ADMIN_USERNAME"),  // Get from environment variable
            pwd: _getEnv("MONGO_ADMIN_PASSWORD"),  // Get from environment variable
            roles: [{ role: "root", db: "admin" }]
        });
        print("✅ Admin user created.");
    } else {
        print("⚠️ Admin user already exists, skipping creation.");
    }
    // Switch to "mikrDB"
    db = db.getSiblingDB("mikrDB");
    // Create the "roles" collection if it does not exist
    if (!db.getCollectionNames().includes("roles")) {
        db.createCollection("roles");
        db.roles.insertMany([
            { role: "admin", permissions: ["read", "write", "delete"] },
            { role: "editor", permissions: ["read", "write"] },
            { role: "viewer", permissions: ["read"] }
        ]);
        print("✅ 'roles' collection created and initialized.");
    } else {
        print("⚠️ 'roles' collection already exists, skipping.");
    }
    print("🎉 MongoDB initialization completed.");
} catch (e) {
    print("❌ Error during MongoDB initialization: " + e);
}