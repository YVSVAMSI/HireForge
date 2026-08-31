import re

with open("src/pages/Home.js", "r") as f:
    content = f.read()

# Add const FEATURES = getFeatures(profileData); at the start of Home component
home_comp_search = r'export default function Home\([^)]*\)\s*\{([\s\S]*?)const navigate = useNavigate\(\);'
home_comp_replace = r'''export default function Home({ onUploaded, handleSeedMock, loadingSeed }) {
  const { user } = require("../context/AuthContext").useAuth();
  const navigate = useNavigate();
  const [profileData, setProfileData] = useState(null);

  useEffect(() => {
    if (user && user.profile_setup_completed) {
      client.get("/student/me").then(res => setProfileData(res.data)).catch(err => console.error(err));
    }
  }, [user]);

  const FEATURES = getFeatures(profileData);
'''
content = re.sub(r'export default function Home\([^)]*\)\s*\{[\s\S]*?const navigate = useNavigate\(\);[\s\S]*?\}, \[user\]\);', home_comp_replace, content)

with open("src/pages/Home.js", "w") as f:
    f.write(content)
