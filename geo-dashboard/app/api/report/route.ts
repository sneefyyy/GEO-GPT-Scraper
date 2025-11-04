import { NextResponse } from 'next/server'
import fs from 'fs'
import path from 'path'

export async function GET() {
  try {
    // Read the JSON report file from the parent directory (where the scraper saves it)
    const reportPath = path.join(process.cwd(), '..', 'geo_analysis_report.json')
    
    console.log('Looking for report at:', reportPath)
    console.log('File exists:', fs.existsSync(reportPath))
    
    // Check if file exists
    if (!fs.existsSync(reportPath)) {
      console.error('Report file not found at:', reportPath)
      return NextResponse.json(
        { error: 'Report file not found. Run the scraper first to generate a GEO analysis.' },
        { status: 404 }
      )
    }

    // Read and parse the JSON file
    const content = fs.readFileSync(reportPath, 'utf-8')
    const jsonData = JSON.parse(content)
    
    console.log('Successfully loaded report with keys:', Object.keys(jsonData))

    return NextResponse.json(jsonData)
  } catch (error) {
    console.error('Error reading report:', error)
    
    if (error instanceof SyntaxError) {
      return NextResponse.json(
        { error: 'Invalid JSON in report file. The analysis may still be generating.' },
        { status: 500 }
      )
    }
    
    return NextResponse.json(
      { error: 'Failed to read report file' },
      { status: 500 }
    )
  }
}
