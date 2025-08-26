import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ScatterChart, Scatter, BarChart, Bar, ResponsiveContainer } from 'recharts';
import { Play, Download, Upload, BarChart3, Home, TrendingUp } from 'lucide-react';
import * as math from 'mathjs';

const HousePricePredictionProject = () => {
  const [data, setData] = useState([]);
  const [model, setModel] = useState(null);
  const [predictions, setPredictions] = useState([]);
  const [metrics, setMetrics] = useState({});
  const [activeTab, setActiveTab] = useState('data');
  const [isTraining, setIsTraining] = useState(false);
  const [predictionInputs, setPredictionInputs] = useState({
    sqft: 2000,
    bedrooms: 3,
    bathrooms: 2,
    age: 10,
    garage: 1,
    location_score: 7
  });

  // Generate synthetic house data
  const generateData = () => {
    const locations = ['Downtown', 'Suburbs', 'Waterfront', 'Rural', 'Urban'];
    const newData = [];
    
    for (let i = 0; i < 1000; i++) {
      const sqft = Math.random() * 2000 + 1000; // 1000-3000 sqft
      const bedrooms = Math.floor(Math.random() * 4) + 2; // 2-5 bedrooms
      const bathrooms = Math.floor(Math.random() * 3) + 1; // 1-3 bathrooms
      const age = Math.random() * 30; // 0-30 years old
      const garage = Math.random() > 0.3 ? 1 : 0; // 70% have garage
      const location = locations[Math.floor(Math.random() * locations.length)];
      const location_score = location === 'Waterfront' ? 9 + Math.random() * 1 :
                           location === 'Downtown' ? 8 + Math.random() * 1 :
                           location === 'Urban' ? 7 + Math.random() * 1 :
                           location === 'Suburbs' ? 6 + Math.random() * 1 :
                           4 + Math.random() * 2;
      
      // Price calculation with realistic relationships
      let price = 50000 + // base price
                 sqft * 150 + // $150 per sqft
                 bedrooms * 10000 + // $10k per bedroom
                 bathrooms * 8000 + // $8k per bathroom
                 (30 - age) * 2000 + // depreciation
                 garage * 15000 + // garage premium
                 location_score * 25000; // location premium
      
      // Add some noise
      price *= (0.9 + Math.random() * 0.2);
      
      newData.push({
        id: i + 1,
        sqft: Math.round(sqft),
        bedrooms,
        bathrooms,
        age: Math.round(age),
        garage,
        location,
        location_score: Math.round(location_score * 10) / 10,
        price: Math.round(price)
      });
    }
    
    setData(newData);
  };

  // Feature engineering
  const engineerFeatures = (rawData) => {
    return rawData.map(house => ({
      ...house,
      price_per_sqft: house.price / house.sqft,
      total_rooms: house.bedrooms + house.bathrooms,
      age_category: house.age < 5 ? 'New' : house.age < 15 ? 'Modern' : 'Mature',
      luxury_score: (house.sqft > 2500 ? 2 : 0) + 
                   (house.bedrooms > 4 ? 1 : 0) + 
                   (house.bathrooms > 2 ? 1 : 0) + 
                   house.garage + 
                   (house.location_score > 8 ? 2 : 0)
    }));
  };

  // Simple linear regression implementation
  const trainLinearRegression = (features, targets) => {
    const n = features.length;
    const m = features[0].length;
    
    // Add bias term
    const X = features.map(row => [1, ...row]);
    const y = targets;
    
    // Normal equation: θ = (X^T * X)^(-1) * X^T * y
    const XT = math.transpose(X);
    const XTX = math.multiply(XT, X);
    const XTX_inv = math.inv(XTX);
    const XTy = math.multiply(XT, y);
    const theta = math.multiply(XTX_inv, XTy);
    
    return theta;
  };

  // Train model
  const trainModel = () => {
    setIsTraining(true);
    
    setTimeout(() => {
      const engineeredData = engineerFeatures(data);
      
      // Prepare features and targets
      const features = engineeredData.map(house => [
        house.sqft,
        house.bedrooms,
        house.bathrooms,
        house.age,
        house.garage,
        house.location_score,
        house.total_rooms,
        house.luxury_score
      ]);
      
      const targets = engineeredData.map(house => house.price);
      
      // Split data (80% train, 20% test)
      const trainSize = Math.floor(features.length * 0.8);
      const trainFeatures = features.slice(0, trainSize);
      const trainTargets = targets.slice(0, trainSize);
      const testFeatures = features.slice(trainSize);
      const testTargets = targets.slice(trainSize);
      
      // Train model
      const theta = trainLinearRegression(trainFeatures, trainTargets);
      
      // Make predictions on test set
      const testPredictions = testFeatures.map(features => {
        const x = [1, ...features];
        return math.dot(x, theta);
      });
      
      // Calculate metrics
      const mse = testPredictions.reduce((sum, pred, i) => {
        return sum + Math.pow(pred - testTargets[i], 2);
      }, 0) / testPredictions.length;
      
      const rmse = Math.sqrt(mse);
      
      const meanTarget = testTargets.reduce((a, b) => a + b) / testTargets.length;
      const tss = testTargets.reduce((sum, target) => sum + Math.pow(target - meanTarget, 2), 0);
      const rss = testPredictions.reduce((sum, pred, i) => sum + Math.pow(pred - testTargets[i], 2), 0);
      const r2 = 1 - (rss / tss);
      
      const predictionData = testTargets.map((actual, i) => ({
        actual,
        predicted: Math.round(testPredictions[i]),
        error: Math.abs(actual - testPredictions[i])
      }));
      
      setModel(theta);
      setPredictions(predictionData);
      setMetrics({
        rmse: Math.round(rmse),
        r2: Math.round(r2 * 1000) / 1000,
        meanAbsoluteError: Math.round(predictionData.reduce((sum, p) => sum + p.error, 0) / predictionData.length)
      });
      
      setIsTraining(false);
    }, 1500);
  };

  // Make single prediction
  const makePrediction = () => {
    if (!model) return;
    
    const features = [
      predictionInputs.sqft,
      predictionInputs.bedrooms,
      predictionInputs.bathrooms,
      predictionInputs.age,
      predictionInputs.garage,
      predictionInputs.location_score,
      predictionInputs.bedrooms + predictionInputs.bathrooms, // total_rooms
      (predictionInputs.sqft > 2500 ? 2 : 0) + 
      (predictionInputs.bedrooms > 4 ? 1 : 0) + 
      (predictionInputs.bathrooms > 2 ? 1 : 0) + 
      predictionInputs.garage + 
      (predictionInputs.location_score > 8 ? 2 : 0) // luxury_score
    ];
    
    const x = [1, ...features];
    const prediction = math.dot(x, model);
    
    return Math.round(prediction);
  };

  // Initialize with sample data
  useEffect(() => {
    generateData();
  }, []);

  // Calculate basic statistics
  const stats = data.length > 0 ? {
    avgPrice: Math.round(data.reduce((sum, house) => sum + house.price, 0) / data.length),
    avgSqft: Math.round(data.reduce((sum, house) => sum + house.sqft, 0) / data.length),
    priceRange: {
      min: Math.min(...data.map(h => h.price)),
      max: Math.max(...data.map(h => h.price))
    }
  } : {};

  // Prepare chart data
  const priceDistribution = data.length > 0 ? 
    Array.from({length: 10}, (_, i) => {
      const min = stats.priceRange.min;
      const max = stats.priceRange.max;
      const bucketSize = (max - min) / 10;
      const bucketMin = min + i * bucketSize;
      const bucketMax = bucketMin + bucketSize;
      const count = data.filter(h => h.price >= bucketMin && h.price < bucketMax).length;
      return {
        range: `$${Math.round(bucketMin/1000)}k-${Math.round(bucketMax/1000)}k`,
        count
      };
    }) : [];

  const sqftVsPrice = data.slice(0, 100).map(house => ({
    sqft: house.sqft,
    price: house.price
  }));

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex justify-center items-center gap-3 mb-4">
            <Home className="w-8 h-8 text-blue-600" />
            <h1 className="text-4xl font-bold text-gray-800">House Price Prediction</h1>
          </div>
          <p className="text-lg text-gray-600">Machine Learning Project with Feature Engineering</p>
        </div>

        {/* Navigation Tabs */}
        <div className="flex justify-center mb-8">
          <div className="bg-white rounded-lg p-1 shadow-lg">
            {['data', 'analysis', 'model', 'predict'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-6 py-2 rounded-md font-medium transition-all ${
                  activeTab === tab 
                    ? 'bg-blue-600 text-white shadow-md' 
                    : 'text-gray-600 hover:text-blue-600'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
                {tab === 'analysis' && <BarChart3 className="inline w-4 h-4 ml-2" />}
                {tab === 'model' && <TrendingUp className="inline w-4 h-4 ml-2" />}
              </button>
            ))}
          </div>
        </div>

        {/* Data Tab */}
        {activeTab === 'data' && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold text-gray-800">Dataset Overview</h2>
                <button
                  onClick={generateData}
                  className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2"
                >
                  <Upload className="w-4 h-4" />
                  Generate New Data
                </button>
              </div>
              
              {data.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-blue-800">Total Houses</h3>
                    <p className="text-2xl font-bold text-blue-600">{data.length}</p>
                  </div>
                  <div className="bg-green-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-green-800">Avg Price</h3>
                    <p className="text-2xl font-bold text-green-600">${stats.avgPrice?.toLocaleString()}</p>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-purple-800">Avg Sqft</h3>
                    <p className="text-2xl font-bold text-purple-600">{stats.avgSqft?.toLocaleString()}</p>
                  </div>
                </div>
              )}

              <div className="overflow-x-auto">
                <table className="w-full border-collapse">
                  <thead>
                    <tr className="bg-gray-50">
                      <th className="border p-2 text-left">ID</th>
                      <th className="border p-2 text-left">Sqft</th>
                      <th className="border p-2 text-left">Bedrooms</th>
                      <th className="border p-2 text-left">Bathrooms</th>
                      <th className="border p-2 text-left">Age</th>
                      <th className="border p-2 text-left">Garage</th>
                      <th className="border p-2 text-left">Location</th>
                      <th className="border p-2 text-left">Price</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.slice(0, 10).map(house => (
                      <tr key={house.id} className="hover:bg-gray-50">
                        <td className="border p-2">{house.id}</td>
                        <td className="border p-2">{house.sqft.toLocaleString()}</td>
                        <td className="border p-2">{house.bedrooms}</td>
                        <td className="border p-2">{house.bathrooms}</td>
                        <td className="border p-2">{house.age}</td>
                        <td className="border p-2">{house.garage ? 'Yes' : 'No'}</td>
                        <td className="border p-2">{house.location}</td>
                        <td className="border p-2 font-semibold">${house.price.toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="text-sm text-gray-500 mt-2">Showing first 10 of {data.length} houses</p>
            </div>
          </div>
        )}

        {/* Analysis Tab */}
        {activeTab === 'analysis' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-xl font-bold mb-4">Price Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={priceDistribution}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="range" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#3B82F6" />
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-xl font-bold mb-4">Square Footage vs Price</h3>
                <ResponsiveContainer width="100%" height={300}>
                  <ScatterChart data={sqftVsPrice}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="sqft" name="Square Feet" />
                    <YAxis dataKey="price" name="Price" />
                    <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                    <Scatter fill="#10B981" />
                  </ScatterChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-lg p-6">
              <h3 className="text-xl font-bold mb-4">Feature Engineering Examples</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-3">
                  <h4 className="font-semibold text-gray-700">Original Features:</h4>
                  <ul className="list-disc list-inside text-gray-600 space-y-1">
                    <li>Square footage</li>
                    <li>Number of bedrooms</li>
                    <li>Number of bathrooms</li>
                    <li>Age of house</li>
                    <li>Garage (yes/no)</li>
                    <li>Location score</li>
                  </ul>
                </div>
                <div className="space-y-3">
                  <h4 className="font-semibold text-gray-700">Engineered Features:</h4>
                  <ul className="list-disc list-inside text-gray-600 space-y-1">
                    <li>Price per square foot</li>
                    <li>Total rooms (bedrooms + bathrooms)</li>
                    <li>Age category (New/Modern/Mature)</li>
                    <li>Luxury score (composite metric)</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Model Tab */}
        {activeTab === 'model' && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-lg p-6">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold text-gray-800">Model Training</h2>
                <button
                  onClick={trainModel}
                  disabled={isTraining || data.length === 0}
                  className={`px-6 py-2 rounded-lg font-medium flex items-center gap-2 ${
                    isTraining || data.length === 0
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : 'bg-green-600 text-white hover:bg-green-700'
                  }`}
                >
                  <Play className="w-4 h-4" />
                  {isTraining ? 'Training...' : 'Train Model'}
                </button>
              </div>

              {isTraining && (
                <div className="flex items-center justify-center p-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                  <span className="ml-3 text-gray-600">Training linear regression model...</span>
                </div>
              )}

              {metrics.rmse && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-blue-800">RMSE</h3>
                    <p className="text-2xl font-bold text-blue-600">${metrics.rmse.toLocaleString()}</p>
                    <p className="text-sm text-gray-600">Root Mean Square Error</p>
                  </div>
                  <div className="bg-green-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-green-800">R² Score</h3>
                    <p className="text-2xl font-bold text-green-600">{metrics.r2}</p>
                    <p className="text-sm text-gray-600">Coefficient of Determination</p>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-lg">
                    <h3 className="font-semibold text-purple-800">MAE</h3>
                    <p className="text-2xl font-bold text-purple-600">${metrics.meanAbsoluteError.toLocaleString()}</p>
                    <p className="text-sm text-gray-600">Mean Absolute Error</p>
                  </div>
                </div>
              )}

              {predictions.length > 0 && (
                <div className="bg-gray-50 p-6 rounded-lg">
                  <h3 className="text-xl font-bold mb-4">Model Performance</h3>
                  <ResponsiveContainer width="100%" height={400}>
                    <ScatterChart data={predictions.slice(0, 50)}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="actual" name="Actual Price" />
                      <YAxis dataKey="predicted" name="Predicted Price" />
                      <Tooltip 
                        formatter={(value, name) => [
                          `$${Math.round(value).toLocaleString()}`, 
                          name === 'actual' ? 'Actual' : 'Predicted'
                        ]} 
                      />
                      <Scatter fill="#8B5CF6" />
                      <Line 
                        type="linear" 
                        dataKey="actual" 
                        stroke="#EF4444" 
                        strokeWidth={2} 
                        dot={false}
                      />
                    </ScatterChart>
                  </ResponsiveContainer>
                  <p className="text-sm text-gray-600 mt-2">
                    Perfect predictions would lie on the diagonal line. Showing first 50 test predictions.
                  </p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Predict Tab */}
        {activeTab === 'predict' && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">Make a Prediction</h2>
              
              {!model ? (
                <div className="text-center p-8">
                  <p className="text-gray-600 mb-4">Please train the model first to make predictions.</p>
                  <button
                    onClick={() => setActiveTab('model')}
                    className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                  >
                    Go to Model Training
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Square Footage
                      </label>
                      <input
                        type="number"
                        value={predictionInputs.sqft}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          sqft: parseInt(e.target.value) || 0
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                        min="500"
                        max="5000"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Bedrooms
                      </label>
                      <input
                        type="number"
                        value={predictionInputs.bedrooms}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          bedrooms: parseInt(e.target.value) || 0
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                        min="1"
                        max="10"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Bathrooms
                      </label>
                      <input
                        type="number"
                        value={predictionInputs.bathrooms}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          bathrooms: parseInt(e.target.value) || 0
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                        min="1"
                        max="5"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Age (years)
                      </label>
                      <input
                        type="number"
                        value={predictionInputs.age}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          age: parseInt(e.target.value) || 0
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                        min="0"
                        max="100"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Garage
                      </label>
                      <select
                        value={predictionInputs.garage}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          garage: parseInt(e.target.value)
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                      >
                        <option value={0}>No</option>
                        <option value={1}>Yes</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Location Score (1-10)
                      </label>
                      <input
                        type="number"
                        value={predictionInputs.location_score}
                        onChange={(e) => setPredictionInputs({
                          ...predictionInputs,
                          location_score: parseFloat(e.target.value) || 0
                        })}
                        className="w-full p-2 border border-gray-300 rounded-lg"
                        min="1"
                        max="10"
                        step="0.1"
                      />
                    </div>
                  </div>

                  <div className="flex items-center justify-center">
                    <div className="text-center">
                      <h3 className="text-xl font-bold text-gray-800 mb-4">Predicted Price</h3>
                      <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg p-8">
                        <div className="text-4xl font-bold">
                          ${makePrediction()?.toLocaleString()}
                        </div>
                      </div>
                      <div className="mt-4 p-4 bg-gray-50 rounded-lg text-left">
                        <h4 className="font-semibold mb-2">Feature Summary:</h4>
                        <ul className="text-sm text-gray-600 space-y-1">
                          <li>Total Rooms: {predictionInputs.bedrooms + predictionInputs.bathrooms}</li>
                          <li>Age Category: {predictionInputs.age < 5 ? 'New' : predictionInputs.age < 15 ? 'Modern' : 'Mature'}</li>
                          <li>Luxury Score: {(predictionInputs.sqft > 2500 ? 2 : 0) + 
                                           (predictionInputs.bedrooms > 4 ? 1 : 0) + 
                                           (predictionInputs.bathrooms > 2 ? 1 : 0) + 
                                           predictionInputs.garage + 
                                           (predictionInputs.location_score > 8 ? 2 : 0)}</li>
                        </ul>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default HousePricePredictionProject;
